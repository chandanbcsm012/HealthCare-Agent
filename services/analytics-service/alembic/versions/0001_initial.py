"""initial: create booking_facts table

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
        "booking_facts",
        sa.Column(
            "appointment_id",
            postgresql.UUID(as_uuid=True),
            primary_key=True,
            nullable=False,
        ),
        sa.Column("booking_date", sa.Date(), nullable=False),
        sa.Column("service_type", sa.String(length=64), nullable=False),
        sa.Column("status", sa.String(length=32), nullable=False),
        sa.Column(
            "revenue",
            sa.Numeric(precision=12, scale=2),
            nullable=False,
            server_default=sa.text("0"),
        ),
    )
    op.create_index(op.f("ix_booking_facts_status"), "booking_facts", ["status"])
    op.create_index(op.f("ix_booking_facts_booking_date"), "booking_facts", ["booking_date"])


def downgrade() -> None:
    op.drop_index(op.f("ix_booking_facts_booking_date"), table_name="booking_facts")
    op.drop_index(op.f("ix_booking_facts_status"), table_name="booking_facts")
    op.drop_table("booking_facts")
