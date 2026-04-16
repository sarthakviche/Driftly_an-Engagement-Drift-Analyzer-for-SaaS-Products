"""
app/models/user.py
──────────────────
The `users` table — the root entity of the system.
All other records (sessions, events, metrics) relate back to a User.
"""

from datetime import datetime, timezone

from sqlalchemy import DateTime, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    # Relationships (lazy by default; explicit joins used in analytics)
    sessions: Mapped[list["Session"]] = relationship(  # type: ignore[name-defined]
        "Session", back_populates="user", cascade="all, delete-orphan"
    )
    events: Mapped[list["Event"]] = relationship(  # type: ignore[name-defined]
        "Event", back_populates="user", cascade="all, delete-orphan"
    )
    metrics: Mapped[list["EngagementMetric"]] = relationship(  # type: ignore[name-defined]
        "EngagementMetric", back_populates="user", cascade="all, delete-orphan"
    )
    retention_status: Mapped["RetentionStatus"] = relationship(  # type: ignore[name-defined]
        "RetentionStatus", back_populates="user", uselist=False, cascade="all, delete-orphan"
    )

    __table_args__ = (
        Index("ix_users_created_at", "created_at"),
    )

    def __repr__(self) -> str:
        return f"<User id={self.id} created_at={self.created_at}>"
