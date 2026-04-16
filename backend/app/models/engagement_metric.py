"""
app/models/engagement_metric.py
────────────────────────────────
Pre-computed engagement metrics per user per time window.
Written by the background job — avoids recomputing expensive aggregations on
every API request.

time_window values: "daily" | "weekly"
"""

from datetime import datetime, timezone

from sqlalchemy import DateTime, Float, ForeignKey, Index, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class EngagementMetric(Base):
    __tablename__ = "engagement_metrics"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    # "daily" or "weekly"
    time_window: Mapped[str] = mapped_column(String(10), nullable=False)
    # Start of the aggregated window (Monday for weekly, date for daily)
    window_start: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False
    )
    session_count: Mapped[int] = mapped_column(Integer, default=0)
    avg_session_duration: Mapped[float] = mapped_column(Float, default=0.0)
    event_count: Mapped[int] = mapped_column(Integer, default=0)
    computed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
    )

    user: Mapped["User"] = relationship("User", back_populates="metrics")  # type: ignore[name-defined]

    __table_args__ = (
        Index("ix_em_user_id", "user_id"),
        Index("ix_em_user_window", "user_id", "time_window", "window_start"),
    )

    def __repr__(self) -> str:
        return (
            f"<EngagementMetric user={self.user_id} "
            f"window={self.time_window}@{self.window_start.date()} "
            f"sessions={self.session_count}>"
        )
