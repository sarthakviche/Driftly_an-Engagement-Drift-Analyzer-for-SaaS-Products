"""
Seed script to generate a highly realistic dataset for 'Stark Industries'.
Run from the backend directory: python seed_stark_industries.py
"""
import sys
import os
import random
from datetime import datetime, timedelta, date

# Ensure imports work
sys.path.insert(0, os.path.dirname(__file__))

from dotenv import load_dotenv
load_dotenv(override=True)

from database import SessionLocal, engine
import models
from analytics import compute_engagement_metrics, compute_retention_status, compute_feature_usage
from main import run_batch_predictions
from sqlalchemy import text

db = SessionLocal()

def seed_stark_industries():
    org_name = "Stark Industries"
    print(f"Checking for organization: {org_name}...")
    
    # 1. Create or get organization
    org = db.query(models.Organization).filter(models.Organization.name == org_name).first()
    if not org:
        org = models.Organization(name=org_name, created_at=datetime.utcnow() - timedelta(weeks=10))
        db.add(org)
        db.commit()
        db.refresh(org)
        print(f"Created new organization: {org_name} (ID: {org.id})")
    else:
        print(f"Found existing organization: {org_name} (ID: {org.id})")
        # Wipe existing data for this org to generate fresh
        print("Wiping existing data for this organization...")
        user_ids = [u.id for u in db.query(models.User.id).filter(models.User.org_id == org.id).all()]
        if user_ids:
            db.query(models.FeatureUsage).filter(models.FeatureUsage.org_id == org.id).delete(synchronize_session=False)
            db.query(models.RetentionStatus).filter(models.RetentionStatus.user_id.in_(user_ids)).delete(synchronize_session=False)
            db.query(models.EngagementMetric).filter(models.EngagementMetric.user_id.in_(user_ids)).delete(synchronize_session=False)
            db.query(models.Event).filter(models.Event.user_id.in_(user_ids)).delete(synchronize_session=False)
            db.query(models.Session).filter(models.Session.user_id.in_(user_ids)).delete(synchronize_session=False)
            db.query(models.User).filter(models.User.org_id == org.id).delete(synchronize_session=False)
            db.commit()
            
    # Fix sequence desync just in case
    try:
        db.execute(text("SELECT setval('users_id_seq', COALESCE((SELECT MAX(id)+1 FROM users), 1), false)"))
        db.commit()
    except Exception:
        db.rollback()

    # 2. Configuration for realistic data
    NUM_USERS = 800
    NUM_WEEKS = 6
    now = datetime.utcnow()
    WEEK0 = (now - timedelta(weeks=NUM_WEEKS - 1)).date()
    
    # Stark Industries specific features
    EVENT_TYPES = ["login", "feature_use", "button_click", "page_view", "search", "logout", "export"]
    FEATURES = [
        "arc_reactor_diagnostics", "suit_calibration", "jarvis_query", 
        "weapon_systems", "flight_logs", "defense_grid", 
        "hologram_projection", "stark_network", "resource_allocation"
    ]
    
    # Behavioral Profiles
    PROFILES = {
        "active":    {"prob": 0.40, "sessions": (8, 18), "drift": 0.0},
        "declining": {"prob": 0.25, "sessions": (4, 9),  "drift": -0.15},
        "at_risk":   {"prob": 0.20, "sessions": (2, 5),  "drift": -0.40},
        "churned":   {"prob": 0.15, "sessions": (0, 2),  "drift": -0.70},
    }

    def pick_profile():
        r = random.random()
        cum = 0
        for name, cfg in PROFILES.items():
            cum += cfg["prob"]
            if r < cum:
                return name, cfg
        return "active", PROFILES["active"]

    print(f"Generating {NUM_USERS} synthetic users and behavioral data...")
    created_users = 0
    total_sessions = 0
    total_events = 0

    for _ in range(NUM_USERS):
        profile_name, cfg = pick_profile()
        u = models.User(
            org_id=org.id, 
            external_id=f"stark_emp_{random.randint(10000,99999)}", 
            created_at=now - timedelta(weeks=NUM_WEEKS + random.randint(1, 10))
        )
        db.add(u)
        db.flush()
        created_users += 1

        for week_idx in range(NUM_WEEKS):
            wstart = WEEK0 + timedelta(weeks=week_idx)
            wstart = wstart - timedelta(days=wstart.weekday())

            trend_factor = max(0.05, 1.0 + cfg["drift"] * week_idx)
            lo, hi = cfg["sessions"]
            num_sess = max(0, int(random.randint(lo, hi) * trend_factor + random.gauss(0, 0.5)))

            # Churned users drop to 0 in last weeks
            if profile_name == "churned" and week_idx >= NUM_WEEKS - 2:
                num_sess = 0
            # At-risk drop sharply
            if profile_name == "at_risk" and week_idx == NUM_WEEKS - 1:
                num_sess = max(0, num_sess // 3)

            for _ in range(num_sess):
                day_off = random.randint(0, 6)
                hour = random.randint(7, 22) # Work hours + overtime
                start_dt = datetime(wstart.year, wstart.month, wstart.day, hour, random.randint(0, 59)) + timedelta(days=day_off)
                dur_mins = random.randint(5, 120)
                end_dt = start_dt + timedelta(minutes=dur_mins)

                sess = models.Session(user_id=u.id, start_time=start_dt, end_time=end_dt, duration=dur_mins * 60.0)
                db.add(sess)
                db.flush()
                total_sessions += 1

                num_ev = random.randint(3, 20)
                for _ in range(num_ev):
                    ev_ts = start_dt + timedelta(seconds=random.randint(0, dur_mins * 60))
                    ev_type = random.choice(EVENT_TYPES)
                    
                    # Feature use logic
                    feat = None
                    if ev_type == "feature_use":
                        feat = random.choice(FEATURES)
                    elif random.random() > 0.6:
                        feat = random.choice(FEATURES)
                        
                    db.add(models.Event(user_id=u.id, session_id=sess.id, event_type=ev_type, feature_name=feat, timestamp=ev_ts))
                    total_events += 1

        if created_users % 100 == 0:
            db.commit()
            print(f"  Processed {created_users}/{NUM_USERS} users...")

    db.commit()
    print(f"Data generated! Sessions: {total_sessions}, Events: {total_events}")

    # 3. Post-simulation Analytics Pipeline
    print("Running Analytics Pipeline (Metrics, Usage, Retention)...")
    compute_engagement_metrics(db, org_id=org.id)
    compute_feature_usage(db, org_id=org.id)
    compute_retention_status(db, org_id=org.id)

    print("Running Machine Learning Churn Predictions...")
    try:
        # We need a mock user object to pass to run_batch_predictions
        class MockUser:
            def __init__(self, org_id):
                self.org_id = org_id
                
        run_batch_predictions(db=db, current_user=MockUser(org.id))
        print("ML Predictions & SHAP Explainability complete.")
    except Exception as e:
        print(f"Warning: ML batch skipped: {e}")

    print("\n✅ Seed complete! Stark Industries is now populated.")

if __name__ == "__main__":
    seed_stark_industries()
    db.close()
