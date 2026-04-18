import asyncio
import logging
from datetime import datetime, timezone, timedelta
import random

from sqlalchemy.orm import Session
from app.database import SessionLocal, engine, Base
from app.models.user import User
from app.models.session import Session as UserSession
from app.models.event import Event
from app.models.organization import Organization
from app.models.auth_user import AuthUser
from app.models.engagement_metric import EngagementMetric
from app.models.retention_status import RetentionStatus
from app.models.feature_usage import FeatureUsage
from app.services.auth import hash_password

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def seed():
    # Create tables if they don't exist
    Base.metadata.create_all(bind=engine)
    
    db = SessionLocal()
    
    # 0. Check if already seeded
    existing_admin = db.query(AuthUser).filter(AuthUser.email == "admin@driftly.com").first()
    if existing_admin:
        logger.info("Database already seeded. Skipping.")
        return

    # 1. Create Organization
    org = Organization(name="Acme Corp")
    db.add(org)
    db.commit()
    db.refresh(org)
    
    # 2. Create Auth User
    admin = AuthUser(
        email="admin@driftly.com",
        hashed_password=hash_password("password123"),
        full_name="Admin User",
        org_id=org.id
    )
    db.add(admin)
    db.commit()
    
    # 3. Create Users
    users = []
    for _ in range(50):
        u = User(org_id=org.id)
        db.add(u)
        users.append(u)
    db.commit()
    
    # 4. Create Sessions & Events
    now = datetime.now(timezone.utc)
    features = ["Quick Order", "Analytics Hub", "User Segments", "Global Search"]
    
    for u in users:
        # Create 1-10 sessions per user in the last 30 days
        num_sessions = random.randint(1, 10)
        for i in range(num_sessions):
            start_time = now - timedelta(days=random.randint(1, 30), hours=random.randint(0, 23))
            duration = random.randint(30, 3600)
            end_time = start_time + timedelta(seconds=duration)
            
            s = UserSession(
                user_id=u.id,
                org_id=org.id,
                start_time=start_time,
                end_time=end_time,
                duration=duration
            )
            db.add(s)
            db.flush()
            
            # Create 1-5 events per session
            num_events = random.randint(1, 5)
            for j in range(num_events):
                event_type = random.choice(["page_view", "button_click", "feature_use"])
                feature = random.choice(features) if event_type == "feature_use" else None
                
                e = Event(
                    user_id=u.id,
                    org_id=org.id,
                    session_id=s.id,
                    event_type=event_type,
                    feature_name=feature,
                    timestamp=start_time + timedelta(seconds=random.randint(0, duration))
                )
                db.add(e)
                
    db.commit()
    logger.info("Database seeded successfully with org, auth user, users, sessions, and events.")

if __name__ == "__main__":
    seed()
