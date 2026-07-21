"""SQLAlchemy ORM models — mapped separately from `domain/models.py` by design (see
docs/architecture/08-backend-architecture.md, "Why domain models != ORM models").

`doctor_db` already has the `vector` extension enabled by the platform's Postgres init script
(`infra/scripts/init-postgres.sh`); the Alembic migration in `alembic/versions/0001_initial.py`
also does `CREATE EXTENSION IF NOT EXISTS vector` defensively so this table can be created against
a fresh database too.
"""

from __future__ import annotations

import uuid

from pgvector.sqlalchemy import Vector
from sqlalchemy import Float, String
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class DoctorModel(Base):
    __tablename__ = "doctors"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    specialty: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    gender: Mapped[str] = mapped_column(String(32), nullable=False)
    rating: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    city: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    # TODO(milestone-1): nullable pgvector column proves the extension/migration mechanics now;
    # generating embeddings (via shared_py's embedding provider factory) and running similarity
    # search against this column is Milestone 1 scope, not Milestone 0.
    embedding: Mapped[list[float] | None] = mapped_column(Vector(768), nullable=True)
