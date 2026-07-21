"""initial: create recommendation_events and recommendation_items tables

`recommendation_db` has the `pgvector` extension enabled at the database level for future
semantic-similarity work (see docs/architecture/10-database-schema.md#recommendation-service-
recommendation_db-pgvector-enabled), but neither table here needs a `vector` column yet, so this
migration deliberately does not touch the extension (no `CREATE EXTENSION` / `DROP EXTENSION`)
to avoid fighting with however it's provisioned at the infra level.

Revision ID: 0001
Revises:
Create Date: 2026-07-21

"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = "0001"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "recommendation_events",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            primary_key=True,
            nullable=False,
        ),
        sa.Column("user_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("context_type", sa.String(length=32), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
    )
    op.create_index(
        op.f("ix_recommendation_events_user_id"),
        "recommendation_events",
        ["user_id"],
        unique=False,
    )

    op.create_table(
        "recommendation_items",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            primary_key=True,
            nullable=False,
        ),
        sa.Column(
            "recommendation_event_id",
            postgresql.UUID(as_uuid=True),
            nullable=False,
        ),
        sa.Column("item_type", sa.String(length=32), nullable=False),
        sa.Column("item_ref", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("score", sa.Float(), nullable=False),
        sa.ForeignKeyConstraint(
            ["recommendation_event_id"],
            ["recommendation_events.id"],
            name=op.f("fk_recommendation_items_recommendation_event_id_recommendation_events"),
            ondelete="CASCADE",
        ),
    )
    op.create_index(
        op.f("ix_recommendation_items_recommendation_event_id"),
        "recommendation_items",
        ["recommendation_event_id"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index(
        op.f("ix_recommendation_items_recommendation_event_id"),
        table_name="recommendation_items",
    )
    op.drop_table("recommendation_items")
    op.drop_index(op.f("ix_recommendation_events_user_id"), table_name="recommendation_events")
    op.drop_table("recommendation_events")
