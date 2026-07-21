"""SQLAlchemy ORM models — separate from `domain/models.py` (plain Pydantic types business logic
operates on). See docs/architecture/08-backend-architecture.md ("Why domain models != ORM
models").

Milestone 0 only maps `booking_facts`. `cancellation_facts` and `utilization_daily` (see the ERD
in docs/architecture/10-database-schema.md#analytics-service-analytics_db) land alongside the rest
of the KPI-dashboard depth in Milestone 4, once their producing events (`appointment.cancelled`,
`doctor.availability-changed` / `lab.availability-changed`) get their own consumer handlers.
"""

from __future__ import annotations

import uuid
from datetime import date as date_
from decimal import Decimal

from sqlalchemy import Date, Numeric, String
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class BookingFactModel(Base):
    __tablename__ = "booking_facts"

    appointment_id: Mapped[uuid.UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True)
    booking_date: Mapped[date_] = mapped_column(Date, nullable=False, index=True)
    service_type: Mapped[str] = mapped_column(String(64), nullable=False)
    status: Mapped[str] = mapped_column(String(32), nullable=False, index=True)
    revenue: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False, default=0)
