"""
app/api/analytics.py
──────────────────────
Analytics read endpoints:
  GET  /users/{id}/metrics    — engagement metrics time series
  GET  /users/{id}/status     — risk level + drift score
  GET  /at-risk-users         — all Declining + At-Risk users
  GET  /dashboard-summary     — aggregate counts
  GET  /export/at-risk-csv    — CSV download of at-risk users
"""

import csv
import io
import logging
from typing import Any

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session as DBSession

from app.database import get_db
from app.models.engagement_metric import EngagementMetric
from app.models.user import User
from app.schemas.analytics import DashboardSummary, AtRiskUserRow, UserMetricsResponse
from app.schemas.engagement_metric import EngagementMetricRead
from app.services import analytics as svc

logger = logging.getLogger(__name__)
router = APIRouter(tags=["Analytics"])


@router.get("/dashboard-summary", response_model=DashboardSummary)
def dashboard_summary(db: DBSession = Depends(get_db)):
    """Aggregate user counts for the dashboard header."""
    return svc.get_dashboard_summary(db)


@router.get("/at-risk-users", response_model=list[AtRiskUserRow])
def at_risk_users(db: DBSession = Depends(get_db)):
    """Return all Declining and At-Risk users, sorted by drift score (worst first)."""
    return svc.get_at_risk_users(db)


@router.get("/users/{user_id}/metrics", response_model=UserMetricsResponse)
def user_metrics(user_id: int, db: DBSession = Depends(get_db)):
    """
    Return pre-computed engagement metrics for a user.
    Ordered by window_start ascending for time-series charting.
    """
    user = db.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail=f"User {user_id} not found")

    metrics = (
        db.query(EngagementMetric)
        .filter(
            EngagementMetric.user_id == user_id,
            EngagementMetric.time_window == "weekly",
        )
        .order_by(EngagementMetric.window_start.asc())
        .all()
    )

    return {
        "user_id": user_id,
        "metrics": [EngagementMetricRead.model_validate(m) for m in metrics],
    }


@router.get("/users/{user_id}/status")
def user_status(user_id: int, db: DBSession = Depends(get_db)):
    """Return risk classification and drift score for one user."""
    user = db.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail=f"User {user_id} not found")

    return svc.get_user_status(db, user_id)


@router.get("/export/at-risk-csv")
def export_at_risk_csv(db: DBSession = Depends(get_db)):
    """
    Download a CSV of all Declining and At-Risk users.
    Useful for exporting to CRM or email tools.
    """
    rows = svc.get_at_risk_users(db)

    output = io.StringIO()
    writer = csv.DictWriter(
        output,
        fieldnames=["user_id", "risk_level", "drift_score", "last_activity",
                    "session_count_last_week", "event_count_last_week"],
    )
    writer.writeheader()
    for row in rows:
        writer.writerow(row)

    output.seek(0)
    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=at_risk_users.csv"},
    )
