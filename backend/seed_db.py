"""
Seed script: populates the driftly database with 6 weeks of realistic user data.
Run from the backend/ directory:  python seed_db.py
"""
import sys, os, random
from datetime import datetime, timedelta, date

# Ensure imports work without package structure
sys.path.insert(0, os.path.dirname(__file__))

from dotenv import load_dotenv
load_dotenv(override=True)

from database import SessionLocal, engine
import models
from models import Base
from analytics import compute_engagement_metrics, compute_retention_status, compute_feature_usage

Base.metadata.drop_all(bind=engine)
Base.metadata.create_all(bind=engine)

db = SessionLocal()

# ── Config ─────────────────────────────────────────────────────────────────
NUM_USERS       = 120
NUM_WEEKS       = 6
WEEK0           = date(2026, 3, 2)   # Earliest week-start (Monday)
EVENT_TYPES     = ["login", "feature_use", "button_click", "page_view", "search", "logout"]
FEATURES        = ["search", "order", "payment", "profile", "recommendation",
                   "analytics", "export", "notifications", "settings", "chat"]

# Churn / activity profiles
PROFILES = {
    "power":     {"prob": 0.25, "sessions_range": (6, 14), "drift_trend": 0.0},
    "regular":   {"prob": 0.40, "sessions_range": (3,  8), "drift_trend": -0.05},
    "declining": {"prob": 0.20, "sessions_range": (1,  4), "drift_trend": -0.20},
    "churned":   {"prob": 0.15, "sessions_range": (0,  1), "drift_trend": -0.55},
}

def pick_profile():
    r = random.random()
    cumulative = 0
    for name, cfg in PROFILES.items():
        cumulative += cfg["prob"]
        if r < cumulative:
            return name, cfg
    return "regular", PROFILES["regular"]

def week_start(week_index):
    return WEEK0 + timedelta(weeks=week_index)

# ── Wipe existing data ──────────────────────────────────────────────────────
print("Clearing existing data...")
db.query(models.FeatureUsage).delete()
db.query(models.RetentionStatus).delete()
db.query(models.EngagementMetric).delete()
db.query(models.Event).delete()
db.query(models.Session).delete()
db.query(models.User).delete()
db.query(models.AuthUser).delete()
db.query(models.Organization).delete()
db.commit()

# ── Create Orgs and AuthUsers ───────────────────────────────────────────────
print("Creating Organizations and Auth Users...")
import bcrypt
def hash_pw(pw):
    return bcrypt.hashpw(pw.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

org1 = models.Organization(name="Stark Industries")
org2 = models.Organization(name="Wayne Enterprises")
db.add_all([org1, org2])
db.commit()

auth1 = models.AuthUser(email="tony@stark.com", password_hash=hash_pw("password"), org_id=org1.id, role="admin")
auth2 = models.AuthUser(email="bruce@wayne.com", password_hash=hash_pw("password"), org_id=org2.id, role="admin")
db.add_all([auth1, auth2])
db.commit()

org_ids = [org1.id, org2.id]

# ── Create users ────────────────────────────────────────────────────────────
print(f"Creating {NUM_USERS} users...")
users = []
user_profiles = {}
for i in range(1, NUM_USERS + 1):
    u = models.User(id=i, org_id=random.choice(org_ids), created_at=datetime.utcnow() - timedelta(weeks=NUM_WEEKS + 1))
    db.add(u)
    profile_name, profile_cfg = pick_profile()
    user_profiles[i] = (profile_name, profile_cfg)
db.commit()

# ── Generate sessions + events ──────────────────────────────────────────────
print("Generating sessions and events...")
total_sessions = 0
for user_id in range(1, NUM_USERS + 1):
    profile_name, cfg = user_profiles[user_id]
    for week_idx in range(NUM_WEEKS):
        wstart = week_start(week_idx)

        # Apply drift trend — late weeks have fewer sessions for declining users
        trend_factor = max(0.05, 1.0 + cfg["drift_trend"] * week_idx)
        lo, hi = cfg["sessions_range"]
        num_sessions = max(0, int(random.randint(lo, hi) * trend_factor + random.gauss(0, 0.5)))

        for _ in range(num_sessions):
            day_offset    = random.randint(0, 6)
            hour          = random.randint(7, 22)
            minute        = random.randint(0, 59)
            start_dt      = datetime(wstart.year, wstart.month, wstart.day, hour, minute) + timedelta(days=day_offset)
            duration_mins = random.randint(3, 75)
            end_dt        = start_dt + timedelta(minutes=duration_mins)

            session = models.Session(
                user_id=user_id,
                start_time=start_dt,
                end_time=end_dt,
                duration=duration_mins * 60.0,
            )
            db.add(session)
            db.flush()

            # Events per session
            num_events = random.randint(2, 12)
            for ev_i in range(num_events):
                ev_ts = start_dt + timedelta(seconds=random.randint(0, duration_mins * 60))
                event = models.Event(
                    user_id=user_id,
                    session_id=session.id,
                    event_type=random.choice(EVENT_TYPES),
                    feature_name=random.choice(FEATURES) if random.random() > 0.15 else None,
                    timestamp=ev_ts,
                )
                db.add(event)
            total_sessions += 1

        if total_sessions % 200 == 0:
            db.commit()   # periodic flush

db.commit()
print(f"  Created {total_sessions} sessions")

# ── Compute analytics ───────────────────────────────────────────────────────
print("Computing engagement metrics...")
compute_engagement_metrics(db)
print("Computing retention status...")
compute_retention_status(db)
print("Computing feature usage...")
compute_feature_usage(db)

db.close()
print("\n✅  Seed complete! Database is ready.")
