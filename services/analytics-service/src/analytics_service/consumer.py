"""Standalone Kafka consumer process for analytics-service.

Run as its own process/container (`python -m analytics_service.consumer`), separate from the
FastAPI app in `main.py` and NOT wired into its lifespan: ingestion (consuming events, writing
projections) and serving (answering dashboard queries) have different scaling/restart needs even
at Milestone 0, and keeping them as separate entrypoints now avoids an awkward retrofit later when
this consumer grows to subscribe to the rest of the event catalog (Milestone 4).

Milestone 0 wires up exactly one topic end-to-end: `healthcare.appointment.booked.v1` ->
`BookingFact` (see docs/architecture/04-event-catalog.md). Each `appointment.booked` event upserts
a row with `status="booked"` and `revenue=0` — linking `healthcare.payment.completed.v1` events to
backfill real revenue per booking is deferred to a later milestone.
"""

from __future__ import annotations

import asyncio
from datetime import datetime
from decimal import Decimal
from uuid import UUID

import structlog
from pydantic import BaseModel
from shared_py.events import EventConsumer, EventEnvelope

from analytics_service.config import get_settings
from analytics_service.domain.models import BookingFact
from analytics_service.infra.db.repository import SqlAlchemyBookingFactRepository
from analytics_service.infra.db.session import get_sessionmaker
from analytics_service.infra.events import TOPIC_APPOINTMENT_BOOKED

logger = structlog.get_logger()

GROUP_ID = "analytics-service"


class AppointmentBookedPayload(BaseModel):
    """Consumer-side payload model for `healthcare.appointment.booked.v1`, matching the event
    catalog's summary column for this topic:
    `appointment_id, patient_id, family_member_id, doctor_id|lab_id, service_type, scheduled_at,
    location, status`.

    Owned here (not in `shared_py`) per docs/architecture/04-event-catalog.md — every consumer
    defines its own copy of the payload shape it depends on rather than sharing a schema module
    with the producer.
    """

    appointment_id: UUID
    patient_id: UUID
    family_member_id: UUID | None = None
    doctor_id: UUID | None = None
    lab_id: UUID | None = None
    service_type: str
    scheduled_at: datetime
    location: str | None = None
    status: str


async def handle_appointment_booked(raw_message: bytes) -> None:
    """Deserialize an `EventEnvelope[AppointmentBookedPayload]` from the raw Kafka message value
    and upsert the corresponding `BookingFact` row.

    Kept as a standalone function (rather than a method on a class holding broker state) so it
    can be unit-tested by calling it directly with serialized bytes, without spinning up
    `EventConsumer` or a broker.
    """
    envelope = EventEnvelope[AppointmentBookedPayload].model_validate_json(raw_message)
    payload = envelope.payload

    fact = BookingFact(
        appointment_id=payload.appointment_id,
        booking_date=payload.scheduled_at.date(),
        service_type=payload.service_type,
        status="booked",
        revenue=Decimal("0"),
    )

    sessionmaker = get_sessionmaker()
    async with sessionmaker() as session:
        repository = SqlAlchemyBookingFactRepository(session)
        await repository.upsert(fact)

    logger.info(
        "booking_fact_upserted",
        appointment_id=str(fact.appointment_id),
        event_id=envelope.event_id,
    )


async def main() -> None:
    settings = get_settings()
    consumer = EventConsumer(
        topics=[TOPIC_APPOINTMENT_BOOKED],
        bootstrap_servers=settings.kafka_bootstrap_servers,
        group_id=GROUP_ID,
    )
    await consumer.start()
    logger.info("consumer_started", topics=[TOPIC_APPOINTMENT_BOOKED], group_id=GROUP_ID)
    try:
        await consumer.run(handle_appointment_booked)
    finally:
        await consumer.stop()


if __name__ == "__main__":
    asyncio.run(main())
