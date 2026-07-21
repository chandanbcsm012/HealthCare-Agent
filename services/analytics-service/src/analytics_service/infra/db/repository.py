"""SQLAlchemy implementation of `domain.repository.BookingFactRepository`, plus the thin
ORM-model <-> domain-model mapping function referenced in
docs/architecture/08-backend-architecture.md.
"""

from __future__ import annotations

from sqlalchemy import func, select
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.ext.asyncio import AsyncSession

from analytics_service.domain.models import BookingFact
from analytics_service.infra.db.models import BookingFactModel


def _to_domain(model: BookingFactModel) -> BookingFact:
    return BookingFact(
        appointment_id=model.appointment_id,
        booking_date=model.booking_date,
        service_type=model.service_type,
        status=model.status,
        revenue=model.revenue,
    )


class SqlAlchemyBookingFactRepository:
    """Implements `analytics_service.domain.repository.BookingFactRepository`."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def upsert(self, fact: BookingFact) -> BookingFact:
        """`INSERT ... ON CONFLICT (appointment_id) DO UPDATE` so a re-delivered or corrected
        `appointment.booked` event replaces the existing row instead of raising a duplicate-key
        error (Kafka delivery is at-least-once)."""
        stmt = pg_insert(BookingFactModel).values(
            appointment_id=fact.appointment_id,
            booking_date=fact.booking_date,
            service_type=fact.service_type,
            status=fact.status,
            revenue=fact.revenue,
        )
        stmt = stmt.on_conflict_do_update(
            index_elements=[BookingFactModel.appointment_id],
            set_={
                "booking_date": stmt.excluded.booking_date,
                "service_type": stmt.excluded.service_type,
                "status": stmt.excluded.status,
                "revenue": stmt.excluded.revenue,
            },
        )
        await self._session.execute(stmt)
        await self._session.commit()
        return fact

    async def count_by_status(self) -> dict[str, int]:
        result = await self._session.execute(
            select(BookingFactModel.status, func.count())
            .select_from(BookingFactModel)
            .group_by(BookingFactModel.status)
        )
        return {status: count for status, count in result.all()}
