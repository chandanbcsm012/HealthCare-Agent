"""Framework-free domain entities. Kept separate from `infra/db/models.py` (the SQLAlchemy ORM
mapping) so business logic never depends on a database session — see
docs/architecture/08-backend-architecture.md ("Why domain models != ORM models").

Milestone 0 only models `BookingFact` (see docs/architecture/10-database-schema.md
#analytics-service-analytics_db). `CANCELLATION_FACTS` and `UTILIZATION_DAILY` from that same ERD
land alongside the rest of the KPI-dashboard depth in Milestone 4.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel


class BookingFact(BaseModel):
    """One row of the `booking_facts` read-model projection, built from
    `healthcare.appointment.booked.v1` events (see `analytics_service.consumer`).

    `revenue` defaults to 0 here: linking `healthcare.payment.completed.v1` events to backfill
    real revenue per booking is a later milestone.
    """

    appointment_id: UUID
    booking_date: date
    service_type: str
    status: str
    revenue: Decimal = Decimal("0")


class BookingAggregates(BaseModel):
    """Aggregate view served by `GET /api/v1/analytics/bookings`."""

    total_bookings: int
    by_status: dict[str, int]
