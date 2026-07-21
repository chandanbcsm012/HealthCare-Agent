"""Standalone Kafka consumer for notification-service.

Subscribes to `healthcare.appointment.booked.v1` (docs/architecture/04-event-catalog.md) and, for
each event, creates a "SENT" `Notification` row directly via its own async DB session — it does
NOT go through the FastAPI app or HTTP.

Deliberately kept separate from `main.py`'s FastAPI lifespan for Milestone 0 simplicity (see
docs/architecture/08-backend-architecture.md): run it as its own process,

    uv run python -m notification_service.consumer

Milestone 2 TODO: consume `healthcare.payment.*` and `healthcare.auth.user-registered.v1` too (per
this service's README "Depends on" section), add real per-channel retry/backoff on top of
`shared_py.events.EventConsumer`'s DLQ escape hatch, and publish
`healthcare.notification.delivery-failed.v1` on terminal failure.
"""

from __future__ import annotations

import asyncio
from datetime import datetime
from uuid import UUID

from pydantic import BaseModel
from shared_py.events import EventConsumer, EventEnvelope
from shared_py.logging import configure_logging, get_logger
from sqlalchemy.ext.asyncio import AsyncSession

from notification_service.config import get_settings
from notification_service.infra.db.models import NotificationModel
from notification_service.infra.db.session import get_sessionmaker

logger = get_logger()

APPOINTMENT_BOOKED_TOPIC = "healthcare.appointment.booked.v1"


class AppointmentBookedPayload(BaseModel):
    """Mirrors the `healthcare.appointment.booked.v1` payload summary in
    docs/architecture/04-event-catalog.md. Defined here, not in `shared_py`, per
    CONTRIBUTING.md: payload schemas are owned by consumers/producers, never by shared
    infrastructure code.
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


async def handle_appointment_booked(raw_value: bytes, session: AsyncSession) -> None:
    """Parse one raw Kafka message value and create a "SENT" notification row from it.

    Kept as a standalone function (rather than a closure) so it can be unit-tested directly with
    an in-memory `EventEnvelope` and a real (testcontainers) `AsyncSession` — no Kafka broker
    required. See tests/unit/test_consumer.py.
    """
    envelope = EventEnvelope[AppointmentBookedPayload].model_validate_json(raw_value)
    payload = envelope.payload

    notification = NotificationModel(
        channel="email",
        recipient_ref=str(payload.patient_id),
        template_id="appointment_booked",
        status="SENT",
    )
    session.add(notification)
    await session.commit()

    logger.info(
        "notification_created_from_event",
        event_id=envelope.event_id,
        appointment_id=str(payload.appointment_id),
        notification_id=str(notification.id),
    )


async def main() -> None:
    settings = get_settings()
    configure_logging(
        service_name=settings.service_name,
        log_level=settings.log_level,
        json_output=settings.log_json,
    )

    sessionmaker = get_sessionmaker()
    consumer = EventConsumer(
        topics=[APPOINTMENT_BOOKED_TOPIC],
        bootstrap_servers=settings.kafka_bootstrap_servers,
        group_id="notification-service",
    )
    await consumer.start()
    logger.info("consumer_started", topics=[APPOINTMENT_BOOKED_TOPIC])

    async def handler(raw_value: bytes) -> None:
        async with sessionmaker() as session:
            await handle_appointment_booked(raw_value, session)

    try:
        await consumer.run(handler)
    finally:
        await consumer.stop()


if __name__ == "__main__":
    asyncio.run(main())
