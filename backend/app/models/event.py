"""
app/models/event.py
───────────────────
The `events` table — atomic user actions (clicks, page views, feature use, etc.).
High-cardinality; indexed for efficient time-range aggregation.
Now includes: org_id, session_id (nullable), feature_name, metadata JSONB.
"""

from datetime import datetime, timezone
from typing import Any

from sqlalchemy import DateTime, ForeignKey, Index, Integer, String
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Event(Base):
    __tablename__ = "events"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    session_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("sessions.id", ondelete="SET NULL"), nullable=True
    )
    org_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False
    )
    # Flexible string label: "page_view", "button_click", "search", "feature_use", etc.
    event_type: Mapped[str] = mapped_column(String(100), nullable=False)
    # Which feature was involved (nullable for generic events)
    feature_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    timestamp: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
    # Arbitrary JSON metadata (page, properties, etc.)
    event_metadata: Mapped[dict[str, Any] | None] = mapped_column("metadata", JSONB, nullable=True)

    user: Mapped["User"] = relationship("User", back_populates="events")  # type: ignore[name-defined]

    __table_args__ = (
        # MANDATORY INDEXES
        Index("idx_events_user", "user_id"),
        Index("idx_events_time", "timestamp"),
        # Additional performance indexes
        Index("ix_events_org_id", "org_id"),
        Index("ix_events_feature_name", "feature_name"),
        Index("ix_events_user_timestamp", "user_id", "timestamp"),
    )

    def __repr__(self) -> str:
        return f"<Event id={self.id} user_id={self.user_id} type={self.event_type}>"
