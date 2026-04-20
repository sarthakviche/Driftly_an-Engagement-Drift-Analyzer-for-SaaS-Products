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
import json
from datetime import datetime, timezone
from typing import Optional

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status, BackgroundTasks
from sqlalchemy.orm import Session as DBSession

from app.database import get_db
from app.models.user import User
from app.models.session import Session
from app.models.event import Event
from app.models.ingestion_log import IngestionLog
from app.schemas.user import UserCreate, UserRead
from app.schemas.session import SessionCreate, SessionRead
from app.schemas.event import EventCreate, EventRead
from app.api.dependencies import get_current_org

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
def create_event(
    payload: EventCreate,
    db: DBSession = Depends(get_db),
    org_id: int = Depends(get_current_org),
):
    """Record a user event (click, page_view, etc.)."""
    if not db.get(User, payload.user_id):
        raise HTTPException(status_code=404, detail=f"User {payload.user_id} not found")

    event = Event(
        user_id=payload.user_id,
        org_id=org_id,
        session_id=payload.session_id,
        event_type=payload.event_type,
        feature_name=payload.feature_name,
        timestamp=payload.timestamp,
        event_metadata=payload.metadata,
    )
    db.add(event)
    db.commit()
    db.refresh(event)
    return event


# ── CSV Bulk Ingestion ────────────────────────────────────────────────────────

@router.post("/ingest/csv")
async def ingest_csv(
    file: UploadFile = File(...), 
    db: DBSession = Depends(get_db),
    org_id: int = Depends(get_current_org)
):
    """
    Bulk-ingest from a CSV file.
    Logs ingestion result to ingestion_logs table.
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

    # Create ingestion log entry
    log = IngestionLog(
        org_id=org_id,
        file_name=file.filename,
        status="processing"
    )
    db.add(log)
    db.commit()
    db.refresh(log)

    def ensure_user(uid: int):
        if not db.get(User, uid):
            db.add(User(id=uid))
            db.flush()

    try:
        if "session_start" in headers or "start_time" in headers:
            # ── Session CSV ───────────────────────────────────────────────────
            for i, row in enumerate(reader, start=2):  # row 1 = header
                try:
                    uid = int(row["user_id"])
                    ensure_user(uid)

                    start_key = "session_start" if "session_start" in headers else "start_time"
                    end_key = "session_end" if "session_end" in headers else "end_time"
                    start = datetime.fromisoformat(row[start_key].strip())
                    end = datetime.fromisoformat(row[end_key].strip()) if row.get(end_key, "").strip() else None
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
                    ensure_user(uid)
                    
                    sess_id_raw = row.get("session_id", "").strip()
                    sess_id = int(sess_id_raw) if sess_id_raw else None
                    
                    feat_raw = row.get("feature_name", "").strip()
                    feat = feat_raw if feat_raw else None

                    meta_raw = row.get("metadata", "").strip()
                    meta = json.loads(meta_raw) if meta_raw else None

                    ts = datetime.fromisoformat(row["timestamp"].strip())
                    db.add(Event(
                        user_id=uid, 
                        org_id=org_id,
                        session_id=sess_id,
                        event_type=row["event_type"].strip(), 
                        feature_name=feat,
                        timestamp=ts,
                        event_metadata=meta
                    ))
                    events_added += 1
                except Exception as exc:
                    errors.append(f"Row {i}: {exc}")
        else:
            raise ValueError(
                "CSV headers not recognised. Expected 'start_time'/'session_start' or 'event_type' column."
            )
            
        if errors and (sessions_added > 0 or events_added > 0):
            log.status = "partial"
        elif errors:
            log.status = "failed"
        else:
            log.status = "success"

        log.rows_processed = sessions_added + events_added
        if errors:
            log.error_message = "\n".join(errors[:10])

        db.commit()
    except Exception as e:
        db.rollback()
        log_db = db.get(IngestionLog, log.id)
        if log_db:
            log_db.status = "failed"
            log_db.error_message = str(e)
            db.commit()
        raise HTTPException(status_code=400, detail=str(e))

    return {
        "status": log.status,
        "sessions_added": sessions_added,
        "events_added": events_added,
        "errors": errors[:20],  # cap error list
    }


@router.get("/ingestion-logs")
def get_ingestion_logs(db: DBSession = Depends(get_db), org_id: int = Depends(get_current_org)):
    logs = db.query(IngestionLog).filter(IngestionLog.org_id == org_id).order_by(IngestionLog.created_at.desc()).limit(50).all()
    return logs
