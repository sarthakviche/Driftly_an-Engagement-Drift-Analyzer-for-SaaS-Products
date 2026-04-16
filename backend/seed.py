"""
seed.py
───────
Generates realistic sample data and seeds the database.

Creates:
- 50 users
- Sessions spanning 10 weeks per user (with declining activity in recent weeks)
- Events correlated with sessions
- Runs metric computation + drift detection so the dashboard works immediately

Run: python seed.py
"""

import random
import sys
from datetime import datetime, timedelta, timezone

# Ensure the app package is importable when run from /backend
sys.path.insert(0, ".")

from app.database import SessionLocal, engine
from app.models.user import User
from app.models.session import Session
from app.models.event import Event
from app.services.analytics import compute_engagement_metrics, compute_retention_status

# ── Reproducible randomness ────────────────────────────────────────────────────
random.seed(42)

EVENT_TYPES = [
    "page_view", "button_click", "search", "video_play",
    "form_submit", "feature_use", "download", "share",
]

# ── Control knobs ─────────────────────────────────────────────────────────────
NUM_USERS = 50
NUM_WEEKS = 10          # Historical depth
NOW = datetime.now(timezone.utc)


def week_start(weeks_ago: int) -> datetime:
    """Return the Monday midnight UTC of a given week."""
    today = NOW.replace(hour=0, minute=0, second=0, microsecond=0)
    monday = today - timedelta(days=today.weekday())
    return monday - timedelta(weeks=weeks_ago)


def make_session(user_id: int, week_offset: int, sessions_this_week: int):
    """Generate sessions randomly within a given week window."""
    sessions = []
    ws = week_start(week_offset)
    for _ in range(sessions_this_week):
        start_offset = random.uniform(0, 6 * 24 * 3600)  # random time in the week
        start = ws + timedelta(seconds=start_offset)
        duration = random.uniform(120, 3600)              # 2 min – 1 hour
        end = start + timedelta(seconds=duration)
        sessions.append(
            Session(
                user_id=user_id,
                session_start=start,
                session_end=end,
                duration=duration,
            )
        )
    return sessions


def seed():
    db = SessionLocal()
    try:
        # ── Idempotency check ─────────────────────────────────────────────
        user_count = db.query(User).count()
        if user_count > 0:
            print(f"Database already contains {user_count} users. Skipping seed.")
            return

        print("Seeding database...")

        # ── Users ─────────────────────────────────────────────────────────
        users = []
        for i in range(NUM_USERS):
            user = User(created_at=NOW - timedelta(weeks=NUM_WEEKS + 2))
            db.add(user)
        db.flush()
        users = db.query(User).all()
        print(f"  Created {len(users)} users")

        # ── Sessions + Events ─────────────────────────────────────────────
        session_count = 0
        event_count = 0

        for user in users:
            # Randomly assign behaviour profile
            profile = random.choices(
                ["active", "declining", "at_risk"],
                weights=[50, 30, 20],
            )[0]

            for week_offset in range(NUM_WEEKS, 0, -1):
                # Base sessions per week depends on profile + recency
                if profile == "active":
                    base = random.randint(3, 7)
                    decay = 0.95  # nearly no decay
                elif profile == "declining":
                    base = random.randint(3, 6)
                    decay = 0.75  # 25% weekly decay
                else:  # at_risk
                    base = random.randint(2, 5)
                    decay = 0.50  # 50% weekly decay

                # Apply decay: recent weeks have fewer sessions
                weeks_from_past = NUM_WEEKS - week_offset
                sessions_this_week = max(0, int(base * (decay ** weeks_from_past)))

                sessions = make_session(user.id, week_offset, sessions_this_week)
                db.add_all(sessions)
                session_count += len(sessions)

                # Events: 2-8 per session
                for s in sessions:
                    num_events = random.randint(2, 8)
                    for _ in range(num_events):
                        ts_offset = random.uniform(0, (s.duration or 120))
                        db.add(
                            Event(
                                user_id=user.id,
                                event_type=random.choice(EVENT_TYPES),
                                timestamp=s.session_start + timedelta(seconds=ts_offset),
                            )
                        )
                        event_count += 1

        db.commit()
        print(f"  Created {session_count} sessions, {event_count} events")

        # ── Compute analytics ─────────────────────────────────────────────
        print("  Computing engagement metrics...")
        m = compute_engagement_metrics(db)
        print(f"    → {m} metric rows")

        print("  Computing retention status...")
        r = compute_retention_status(db)
        print(f"    → {r} retention rows")

        print("Seed complete ✅")

    except Exception as exc:
        db.rollback()
        print(f"Seed failed: {exc}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed()
