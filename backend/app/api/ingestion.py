"""
app/api/ingestion.py
─────────────────────
Data ingestion endpoints:
  POST /users            — create a user
  POST /sessions         — record a session
  POST /events           — record an event
  POST /ingest/csv       — bulk-ingest sessions + events from uploaded CSV
"""

import csv
import io
import logging
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from sqlalchemy.orm import Session as DBSession

from app.database import get_db
from app.models.user import User
from app.models.session import Session
from app.models.event import Event
from app.schemas.user import UserCreate, UserRead
from app.schemas.session import SessionCreate, SessionRead
from app.schemas.event import EventCreate, EventRead

logger = logging.getLogger(__name__)
router = APIRouter(tags=["Ingestion"])


# ── Users ─────────────────────────────────────────────────────────────────────

@router.post("/users", response_model=UserRead, status_code=status.HTTP_201_CREATED)
def create_user(payload: UserCreate, db: DBSession = Depends(get_db)):
    """Create a new user. Server assigns id and created_at."""
    user = User()
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@router.get("/users/{user_id}", response_model=UserRead)
def get_user(user_id: int, db: DBSession = Depends(get_db)):
    user = db.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail=f"User {user_id} not found")
    return user


# ── Sessions ──────────────────────────────────────────────────────────────────

@router.post("/sessions", response_model=SessionRead, status_code=status.HTTP_201_CREATED)
def create_session(payload: SessionCreate, db: DBSession = Depends(get_db)):
    """Record a session. Duration is auto-computed if start + end are given."""
    if not db.get(User, payload.user_id):
        raise HTTPException(status_code=404, detail=f"User {payload.user_id} not found")

    session = Session(
        user_id=payload.user_id,
        session_start=payload.session_start,
        session_end=payload.session_end,
        duration=payload.duration,
    )
    db.add(session)
    db.commit()
    db.refresh(session)
    return session


# ── Events ────────────────────────────────────────────────────────────────────

@router.post("/events", response_model=EventRead, status_code=status.HTTP_201_CREATED)
def create_event(payload: EventCreate, db: DBSession = Depends(get_db)):
    """Record a user event (click, page_view, etc.)."""
    if not db.get(User, payload.user_id):
        raise HTTPException(status_code=404, detail=f"User {payload.user_id} not found")

    event = Event(
        user_id=payload.user_id,
        event_type=payload.event_type,
        timestamp=payload.timestamp,
    )
    db.add(event)
    db.commit()
    db.refresh(event)
    return event


# ── CSV Bulk Ingestion ────────────────────────────────────────────────────────

@router.post("/ingest/csv")
async def ingest_csv(file: UploadFile = File(...), db: DBSession = Depends(get_db)):
    """
    Bulk-ingest from a CSV file.

    Supported formats (detected by column headers):

    Sessions CSV:
        user_id, session_start, session_end, duration

    Events CSV:
        user_id, event_type, timestamp

    The endpoint auto-detects which type based on the header row.
    Returns counts of rows inserted.
    """
    if not file.filename or not file.filename.endswith(".csv"):
        raise HTTPException(status_code=400, detail="Only .csv files are accepted")

    content = await file.read()
    text_content = content.decode("utf-8-sig")  # handle BOM
    reader = csv.DictReader(io.StringIO(text_content))
    headers = set(reader.fieldnames or [])

    sessions_added = 0
    events_added = 0
    errors = []

    if "session_start" in headers:
        # ── Session CSV ───────────────────────────────────────────────────
        for i, row in enumerate(reader, start=2):  # row 1 = header
            try:
                uid = int(row["user_id"])
                if not db.get(User, uid):
                    errors.append(f"Row {i}: user {uid} not found")
                    continue

                start = datetime.fromisoformat(row["session_start"].strip())
                end = datetime.fromisoformat(row["session_end"].strip()) if row.get("session_end", "").strip() else None
                dur_raw = row.get("duration", "").strip()
                dur = float(dur_raw) if dur_raw else None

                if dur is None and end is not None:
                    dur = max(0.0, (end - start).total_seconds())

                db.add(Session(user_id=uid, session_start=start, session_end=end, duration=dur))
                sessions_added += 1
            except Exception as exc:
                errors.append(f"Row {i}: {exc}")

    elif "event_type" in headers:
        # ── Event CSV ─────────────────────────────────────────────────────
        for i, row in enumerate(reader, start=2):
            try:
                uid = int(row["user_id"])
                if not db.get(User, uid):
                    errors.append(f"Row {i}: user {uid} not found")
                    continue

                ts = datetime.fromisoformat(row["timestamp"].strip())
                db.add(Event(user_id=uid, event_type=row["event_type"].strip(), timestamp=ts))
                events_added += 1
            except Exception as exc:
                errors.append(f"Row {i}: {exc}")
    else:
        raise HTTPException(
            status_code=400,
            detail="CSV headers not recognised. Expected 'session_start' or 'event_type' column."
        )

    db.commit()
    return {
        "sessions_added": sessions_added,
        "events_added": events_added,
        "errors": errors[:20],  # cap error list
    }
