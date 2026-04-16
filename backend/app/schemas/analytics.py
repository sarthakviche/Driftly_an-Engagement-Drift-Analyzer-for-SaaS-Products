"""
app/schemas/analytics.py
─────────────────────────
Response shapes for the analytics & dashboard endpoints.
These are not ORM-backed — they aggregate data from multiple tables.
"""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel

from app.schemas.engagement_metric import EngagementMetricRead
from app.schemas.retention_status import RetentionStatusRead


class DashboardSummary(BaseModel):
    """Aggregate counts for the top-level dashboard."""
    total_users: int
    active_users: int
    declining_users: int
    at_risk_users: int
    # Percentage of users who are at risk or declining
    drift_rate_pct: float


class AtRiskUserRow(BaseModel):
    """Row in the at-risk users table."""
    user_id: int
    risk_level: str
    drift_score: float
    last_activity: Optional[datetime]   # Most recent session_start
    session_count_last_week: int
    event_count_last_week: int


class UserMetricsResponse(BaseModel):
    """All metrics for a single user (weekly time series)."""
    user_id: int
    metrics: list[EngagementMetricRead]


class UserStatusResponse(BaseModel):
    """Full status for a single user."""
    user_id: int
    status: Optional[RetentionStatusRead]
    recent_session_count: int
    recent_event_count: int
