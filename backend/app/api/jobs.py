"""
app/api/jobs.py
────────────────
Background job trigger endpoints:
  POST /jobs/compute-metrics    — recompute engagement_metrics table
  POST /jobs/update-retention   — recompute retention_status table
  POST /jobs/run-all            — run both in sequence

These can be called manually or triggered by a cron (APScheduler).
"""

import logging

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session as DBSession

from app.database import get_db
from app.services import analytics as svc

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/jobs", tags=["Jobs"])


@router.post("/compute-metrics")
def compute_metrics(db: DBSession = Depends(get_db)):
    """Recompute all engagement metrics from raw sessions + events."""
    count = svc.compute_engagement_metrics(db)
    return {"message": "Engagement metrics recomputed", "rows_inserted": count}


@router.post("/update-retention")
def update_retention(db: DBSession = Depends(get_db)):
    """Detect drift and update retention_status for all users."""
    count = svc.compute_retention_status(db)
    return {"message": "Retention status updated", "rows_upserted": count}


@router.post("/run-all")
def run_all_jobs(db: DBSession = Depends(get_db)):
    """Run metric computation followed by retention status update."""
    metrics_count = svc.compute_engagement_metrics(db)
    retention_count = svc.compute_retention_status(db)
    return {
        "message": "All jobs completed",
        "metrics_rows": metrics_count,
        "retention_rows": retention_count,
    }
