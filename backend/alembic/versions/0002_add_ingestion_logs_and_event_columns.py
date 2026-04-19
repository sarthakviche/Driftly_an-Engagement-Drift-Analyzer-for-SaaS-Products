"""Add ingestion_logs table and new event columns

Revision ID: 0002_add_ingestion_logs_and_event_columns
Revises: 0001_initial
Create Date: 2026-04-19

Changes:
- events table: add org_id, session_id (FK → sessions), feature_name, metadata columns
- ingestion_logs table: create new table to track CSV ingest results
"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "0002_add_ingestion_logs_and_event_columns"
down_revision = "0001_initial"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # ── Patch events table ────────────────────────────────────────────────────
    op.add_column(
        "events",
        sa.Column("org_id", sa.Integer(), nullable=True),
    )
    op.add_column(
        "events",
        sa.Column(
            "session_id",
            sa.Integer(),
            sa.ForeignKey("sessions.id", ondelete="SET NULL"),
            nullable=True,
        ),
    )
    op.add_column(
        "events",
        sa.Column("feature_name", sa.String(length=255), nullable=True),
    )
    op.add_column(
        "events",
        sa.Column("metadata", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
    )

    # Indexes for new event columns
    op.create_index("ix_events_org_id", "events", ["org_id"])
    op.create_index("ix_events_feature_name", "events", ["feature_name"])
    op.create_index("idx_events_user", "events", ["user_id"])
    op.create_index("idx_events_time", "events", ["timestamp"])

    # ── ingestion_logs ────────────────────────────────────────────────────────
    op.create_table(
        "ingestion_logs",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("org_id", sa.Integer(), nullable=False),
        sa.Column("file_name", sa.String(length=255), nullable=False),
        sa.Column("status", sa.String(length=50), nullable=False, server_default="processing"),
        sa.Column("rows_processed", sa.Integer(), nullable=True, server_default="0"),
        sa.Column("error_message", sa.Text(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("NOW()"),
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_ingestion_logs_id", "ingestion_logs", ["id"])
    op.create_index("ix_ingestion_logs_org_id", "ingestion_logs", ["org_id"])
    op.create_index("ix_ingestion_logs_created_at", "ingestion_logs", ["created_at"])


def downgrade() -> None:
    # Drop ingestion_logs
    op.drop_index("ix_ingestion_logs_created_at", table_name="ingestion_logs")
    op.drop_index("ix_ingestion_logs_org_id", table_name="ingestion_logs")
    op.drop_index("ix_ingestion_logs_id", table_name="ingestion_logs")
    op.drop_table("ingestion_logs")

    # Remove event columns
    op.drop_index("idx_events_time", table_name="events")
    op.drop_index("idx_events_user", table_name="events")
    op.drop_index("ix_events_feature_name", table_name="events")
    op.drop_index("ix_events_org_id", table_name="events")
    op.drop_column("events", "metadata")
    op.drop_column("events", "feature_name")
    op.drop_column("events", "session_id")
    op.drop_column("events", "org_id")
