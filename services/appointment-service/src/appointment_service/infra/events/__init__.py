"""Kafka event wiring (EventProducer/Consumer, topic constants, payload schemas) for the events
this service publishes — `healthcare.appointment.booked.v1`, `.rescheduled.v1`, `.cancelled.v1`,
`.waitlisted.v1` — and consumes — `healthcare.payment.completed.v1`, `.failed.v1` (see
docs/architecture/04-event-catalog.md and docs/architecture/03-data-flow/booking-flow.md).

Deferred to Milestone 2 alongside the booking saga: Milestone 0 has no outbox table and no
producer/consumer wiring yet, since there is no state transition to publish from other than
the initial `PENDING_PAYMENT` row created directly by the API request.
"""

from __future__ import annotations
