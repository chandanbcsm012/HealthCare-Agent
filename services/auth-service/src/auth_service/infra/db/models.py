"""SQLAlchemy ORM models — separate from `domain/models.py` (plain Pydantic types business logic
operates on). See docs/architecture/08-backend-architecture.md ("Why domain models != ORM
models").

Milestone 0 only maps the `users` table. `family_members`, `sessions`, and `roles` (see the ERD in
docs/architecture/10-database-schema.md#auth-service-auth_db) land in Milestone 1 alongside real
JWT issuance and family-member management.
"""

from __future__ import annotations

import uuid
from datetime import datetime

from sqlalchemy import DateTime, String
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy.sql import func


class Base(DeclarativeBase):
    pass


class UserModel(Base):
    __tablename__ = "users"

    id: Mapped[uuid.UUID] = mapped_column(
        PGUUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    phone_number: Mapped[str] = mapped_column(String(32), unique=True, nullable=False, index=True)
    email: Mapped[str | None] = mapped_column(String(255), unique=True, nullable=True)
    family_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
