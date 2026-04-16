"""
app/models/retention_status.py
────────────────────────────────
One row per user — the current risk classification.
Updated by the background job after each metric computation cycle.

risk_level: "Active" | "Declining" | "At-Risk"
drift_score: 0–100 (higher = more disengaged)
"""

from datetime import datetime, timezone

from sqlalchemy import DateTime, Float, ForeignKey, Index, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class RetentionStatus(Base):
    __tablename__ = "retention_status"

    # user_id is both PK and FK — one row per user enforced at schema level
    user_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        primary_key=True,
    )
    risk_level: Mapped[str] = mapped_column(
        String(20), nullable=False, default="Active"
    )
    # A normalized 0–100 score derived from the % drop in engagement.
    # 0 = fully active, 100 = completely disengaged.
    drift_score: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    last_updated: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    user: Mapped["User"] = relationship("User", back_populates="retention_status")  # type: ignore[name-defined]

    __table_args__ = (
        # Quick filter for dashboard: WHERE risk_level IN ('Declining', 'At-Risk')
        Index("ix_rs_risk_level", "risk_level"),
        Index("ix_rs_drift_score", "drift_score"),
    )

    def __repr__(self) -> str:
        return (
            f"<RetentionStatus user={self.user_id} "
            f"risk={self.risk_level} score={self.drift_score:.1f}>"
        )
