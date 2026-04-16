"""
app/models/session.py
─────────────────────
The `sessions` table — records each user visit with start/end times.
`duration` (seconds) is computed on insert and stored for fast aggregation.
"""

from datetime import datetime, timezone

from sqlalchemy import DateTime, Float, ForeignKey, Index, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Session(Base):
    __tablename__ = "sessions"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    session_start: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False
    )
    session_end: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    # Duration stored in seconds for simple arithmetic in SQL
    duration: Mapped[float] = mapped_column(Float, nullable=True)

    user: Mapped["User"] = relationship("User", back_populates="sessions")  # type: ignore[name-defined]

    __table_args__ = (
        # Primary filter: find all sessions for a user
        Index("ix_sessions_user_id", "user_id"),
        # Enables efficient time-range scans
        Index("ix_sessions_session_start", "session_start"),
        # Composite: user sessions ordered by time (most common query pattern)
        Index("ix_sessions_user_start", "user_id", "session_start"),
    )

    def __repr__(self) -> str:
        return f"<Session id={self.id} user_id={self.user_id} duration={self.duration}s>"
