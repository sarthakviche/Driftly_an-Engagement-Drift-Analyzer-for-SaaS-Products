"""initial schema

Revision ID: 0001_initial
Revises:
Create Date: 2026-04-15

Creates the full normalized schema:
- users
- sessions
- events
- engagement_metrics
- retention_status
"""

from alembic import op
import sqlalchemy as sa

revision = "0001_initial"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    # ── users ──────────────────────────────────────────────────────────────
    op.create_table(
        "users",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("NOW()"),
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_users_id", "users", ["id"])
    op.create_index("ix_users_created_at", "users", ["created_at"])

    # ── sessions ───────────────────────────────────────────────────────────
    op.create_table(
        "sessions",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("session_start", sa.DateTime(timezone=True), nullable=False),
        sa.Column("session_end", sa.DateTime(timezone=True), nullable=True),
        sa.Column("duration", sa.Float(), nullable=True),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_sessions_id", "sessions", ["id"])
    op.create_index("ix_sessions_user_id", "sessions", ["user_id"])
    op.create_index("ix_sessions_session_start", "sessions", ["session_start"])
    op.create_index("ix_sessions_user_start", "sessions", ["user_id", "session_start"])

    # ── events ─────────────────────────────────────────────────────────────
    op.create_table(
        "events",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("event_type", sa.String(length=100), nullable=False),
        sa.Column(
            "timestamp",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("NOW()"),
        ),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_events_id", "events", ["id"])
    op.create_index("ix_events_user_id", "events", ["user_id"])
    op.create_index("ix_events_timestamp", "events", ["timestamp"])
    op.create_index("ix_events_user_timestamp", "events", ["user_id", "timestamp"])
    op.create_index("ix_events_event_type", "events", ["event_type"])

    # ── engagement_metrics ─────────────────────────────────────────────────
    op.create_table(
        "engagement_metrics",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("time_window", sa.String(length=10), nullable=False),
        sa.Column("window_start", sa.DateTime(timezone=True), nullable=False),
        sa.Column("session_count", sa.Integer(), nullable=True, server_default="0"),
        sa.Column("avg_session_duration", sa.Float(), nullable=True, server_default="0"),
        sa.Column("event_count", sa.Integer(), nullable=True, server_default="0"),
        sa.Column(
            "computed_at",
            sa.DateTime(timezone=True),
            nullable=True,
            server_default=sa.text("NOW()"),
        ),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_em_user_id", "engagement_metrics", ["user_id"])
    op.create_index(
        "ix_em_user_window",
        "engagement_metrics",
        ["user_id", "time_window", "window_start"],
    )

    # ── retention_status ───────────────────────────────────────────────────
    op.create_table(
        "retention_status",
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("risk_level", sa.String(length=20), nullable=False, server_default="Active"),
        sa.Column("drift_score", sa.Float(), nullable=False, server_default="0"),
        sa.Column(
            "last_updated",
            sa.DateTime(timezone=True),
            nullable=True,
            server_default=sa.text("NOW()"),
        ),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("user_id"),
    )
    op.create_index("ix_rs_risk_level", "retention_status", ["risk_level"])
    op.create_index("ix_rs_drift_score", "retention_status", ["drift_score"])


def downgrade() -> None:
    op.drop_table("retention_status")
    op.drop_table("engagement_metrics")
    op.drop_table("events")
    op.drop_table("sessions")
    op.drop_table("users")
