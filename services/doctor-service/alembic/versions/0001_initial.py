"""initial doctors table

Revision ID: 0001
Revises:
Create Date: 2026-07-21

`doctor_db` already has the `vector` extension enabled by the platform's Postgres init script
(`infra/scripts/init-postgres.sh`), so `CREATE EXTENSION` is not strictly required here — it's
included defensively (`IF NOT EXISTS`) so this migration is also safe to run standalone (e.g. in
a test database created straight from `alembic upgrade head`).
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from pgvector.sqlalchemy import Vector

# revision identifiers, used by Alembic.
revision: str = "0001"
down_revision: str | None = None
branch_labels: Sequence[str] | None = None
depends_on: Sequence[str] | None = None


def upgrade() -> None:
    op.execute("CREATE EXTENSION IF NOT EXISTS vector")

    op.create_table(
        "doctors",
        sa.Column("id", sa.Uuid(), primary_key=True, nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("specialty", sa.String(length=255), nullable=False),
        sa.Column("gender", sa.String(length=32), nullable=False),
        sa.Column("rating", sa.Float(), nullable=False, server_default="0"),
        sa.Column("city", sa.String(length=255), nullable=False),
        # TODO(milestone-1): column exists to prove the pgvector extension/migration mechanics;
        # embedding generation + similarity search is Milestone 1 scope (see domain/models.py).
        sa.Column("embedding", Vector(768), nullable=True),
    )
    op.create_index("ix_doctors_specialty", "doctors", ["specialty"])
    op.create_index("ix_doctors_city", "doctors", ["city"])


def downgrade() -> None:
    op.drop_index("ix_doctors_city", table_name="doctors")
    op.drop_index("ix_doctors_specialty", table_name="doctors")
    op.drop_table("doctors")
