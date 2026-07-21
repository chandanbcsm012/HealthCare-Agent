"""SQLAlchemy async ORM models — separate from `domain.models` (see
docs/architecture/08-backend-architecture.md#why-domain-models--orm-models).

Milestone 0 scaffolds `lab_centers` only. `lab_packages`, `package_pricing`, and
`lab_availability_slots` (docs/architecture/10-database-schema.md#lab-service-lab_db) land in
Milestone 1.
"""

from __future__ import annotations

import uuid
from datetime import datetime

from sqlalchemy import Boolean, DateTime, String, UniqueConstraint, false, func
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class LabCenterORM(Base):
    __tablename__ = "lab_centers"
    __table_args__ = (UniqueConstraint("name", "city", name="uq_lab_centers_name_city"),)

    id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    city: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    home_collection_available: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=False, server_default=false()
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
