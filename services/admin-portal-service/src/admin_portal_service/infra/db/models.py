"""SQLAlchemy ORM models — separate from `domain/models.py` (plain Pydantic types business logic
operates on). See docs/architecture/08-backend-architecture.md ("Why domain models != ORM
models").

Milestone 0 only maps the `onboarding_requests` table. `onboarding_documents` and
`platform_config` (see the ERD in
docs/architecture/10-database-schema.md#admin-portal-service-admin_db) land in Milestone 4
alongside real onboarding workflows and platform configuration management.
"""

from __future__ import annotations

import uuid
from datetime import datetime
from typing import Any

from sqlalchemy import DateTime, String
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy.sql import func


class Base(DeclarativeBase):
    pass


class OnboardingRequestModel(Base):
    __tablename__ = "onboarding_requests"

    id: Mapped[uuid.UUID] = mapped_column(
        PGUUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    entity_type: Mapped[str] = mapped_column(String(32), nullable=False, index=True)
    status: Mapped[str] = mapped_column(String(32), nullable=False, default="SUBMITTED")
    submitted_data: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
