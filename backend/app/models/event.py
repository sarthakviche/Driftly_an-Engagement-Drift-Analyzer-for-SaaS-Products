"""
app/models/event.py
───────────────────
The `events` table — atomic user actions (clicks, page views, feature use, etc.).
High-cardinality; indexed for efficient time-range aggregation.
"""

from datetime import datetime, timezone

from sqlalchemy import DateTime, ForeignKey, Index, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Event(Base):
    __tablename__ = "events"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    # Flexible string label: "page_view", "button_click", "search", etc.
    event_type: Mapped[str] = mapped_column(String(100), nullable=False)
    timestamp: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    user: Mapped["User"] = relationship("User", back_populates="events")  # type: ignore[name-defined]

    __table_args__ = (
        Index("ix_events_user_id", "user_id"),
        Index("ix_events_timestamp", "timestamp"),
        Index("ix_events_user_timestamp", "user_id", "timestamp"),
        Index("ix_events_event_type", "event_type"),
    )

    def __repr__(self) -> str:
        return f"<Event id={self.id} user_id={self.user_id} type={self.event_type}>"
