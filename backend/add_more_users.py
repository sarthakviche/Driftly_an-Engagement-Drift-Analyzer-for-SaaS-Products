"""
Script to add more random users and activity to the existing Driftly database without wiping it.
Run from the backend/ directory:  python add_more_users.py
"""
import sys, os, random
from datetime import datetime, timedelta, date
from sqlalchemy import func

# Ensure imports work without package structure
sys.path.insert(0, os.path.dirname(__file__))

from dotenv import load_dotenv
load_dotenv(override=True)

from database import SessionLocal, engine
import models
from analytics import compute_engagement_metrics, compute_retention_status, compute_feature_usage

db = SessionLocal()

# ── Config ─────────────────────────────────────────────────────────────────
ADDITIONAL_USERS = 50
NUM_WEEKS       = 6
# Let's align WEEK0 with the most recent data or a fixed date if needed.
# For simplicity, we'll start from a few weeks ago so there's historical data for these new users.
# You can change WEEK0 if you want them to be strictly newer.
WEEK0           = date.today() - timedelta(weeks=NUM_WEEKS - 1)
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
    # Ensure week starts on a Monday
    w = WEEK0 + timedelta(weeks=week_index)
    return w - timedelta(days=w.weekday())

# ── Find current max user ID ───────────────────────────────────────────────
max_id = db.query(func.max(models.User.id)).scalar()
start_id = (max_id or 0) + 1
end_id = start_id + ADDITIONAL_USERS

# ── Create users ────────────────────────────────────────────────────────────
print(f"Adding {ADDITIONAL_USERS} new users (IDs {start_id} to {end_id - 1})...")
user_profiles = {}
for i in range(start_id, end_id):
    # Set created_at to a random time before the start of their activity
    u = models.User(id=i, created_at=datetime.utcnow() - timedelta(weeks=NUM_WEEKS + 1))
    db.add(u)
    profile_name, profile_cfg = pick_profile()
    user_profiles[i] = (profile_name, profile_cfg)
db.commit()

# ── Generate sessions + events ──────────────────────────────────────────────
print("Generating sessions and events for new users...")
total_sessions = 0
for user_id in range(start_id, end_id):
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
            db.flush() # Flush to get session.id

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
print(f"  Created {total_sessions} new sessions")

# ── Compute analytics ───────────────────────────────────────────────────────
print("Recalculating analytics to include new users...")
# Note: These functions as implemented recalculate for ALL users in the DB.
# This ensures global feature adoption and retention stats are accurate.
compute_engagement_metrics(db)
compute_retention_status(db)
compute_feature_usage(db)

db.close()
print("\n✅  Added new users! Database analytics updated.")
