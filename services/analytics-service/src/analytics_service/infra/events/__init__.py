"""Kafka topic constants shared between the FastAPI app and the standalone consumer process
(`analytics_service.consumer`).

Milestone 0 wires up exactly one topic end-to-end (`healthcare.appointment.booked.v1` ->
`BookingFact`) to prove the ingestion path works; the remaining topics analytics-service is a
declared consumer of in docs/architecture/04-event-catalog.md (`appointment.rescheduled`,
`appointment.cancelled`, `payment.*`, `notification.delivery-failed`, `doctor.availability-changed`,
`lab.availability-changed`, `auth.user-registered`) land their own fact tables + handlers in
Milestone 4 alongside the rest of the KPI-dashboard depth. Payload schemas are owned by each
*producing* service's catalog row; analytics-service defines its own consumer-side Pydantic model
per topic (see `analytics_service.consumer`) rather than importing one from `shared_py`.
"""

from __future__ import annotations

TOPIC_APPOINTMENT_BOOKED = "healthcare.appointment.booked.v1"
