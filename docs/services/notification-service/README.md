# notification-service

**Status**: Milestone 0 skeleton — a real, runnable FastAPI service + Alembic-migrated Postgres
schema + a standalone Kafka consumer, but the "send" is a stub (see below). Real email/SMS/
WhatsApp/push provider integration, scheduled reminders, per-channel retry policy, and DLQ
handling land in Milestone 2. See [../../milestones/roadmap.md](../../milestones/roadmap.md).

## Owns

Notification delivery across email, SMS, WhatsApp, and push channels; scheduled reminders;
per-channel retry policy; dead-letter handling for undeliverable notifications.

Package name: `notification_service` (`services/notification-service/src/notification_service/`).

## API

`POST /api/v1/notifications` — create a notification record. Body:

```json
{ "channel": "email", "recipient_ref": "patient-123", "template_id": "appointment_booked" }
```

Milestone 0: the "send" is a stub — the record is created and its status is flipped straight to
`SENT` (logged, not actually delivered via any provider). Returns `201` with the created record.

`GET /api/v1/notifications/{id}` — `200` with the record, or a `404` `NOT_FOUND` error envelope
(`shared_py.errors.NotFoundError`) if it doesn't exist.

Both routes are unauthenticated in Milestone 0 — no `shared_py.security` dependency is wired into
`api/v1/notifications_router.py` yet. `/healthz`, `/readyz` (checks Postgres via `SELECT 1`), and
`/metrics` are provided by `shared_py.health` / `shared_py.observability` per
[../../architecture/05-api-conventions.md](../../architecture/05-api-conventions.md).

## Database

`notification_db` — see
[../../architecture/10-database-schema.md](../../architecture/10-database-schema.md#notification-service-notification_db).

Milestone 0 maps only the `notifications` table (`id`, `channel`, `recipient_ref`, `template_id`,
`status` default `PENDING`, `created_at`) via SQLAlchemy async ORM
(`src/notification_service/infra/db/models.py`) and Alembic migration `0001_initial`
(`alembic/versions/0001_initial.py`). The `delivery_attempts` child table in the ERD is a
Milestone 2 addition alongside real per-channel retry policy.

## Depends on

`auth-service` (recipient lookup — not yet called in Milestone 0). Consumes
`healthcare.appointment.*`, `healthcare.payment.*`, `healthcare.auth.user-registered.v1`, and
`healthcare.notification.requested.v1` per
[../../architecture/04-event-catalog.md](../../architecture/04-event-catalog.md) — Milestone 0
only wires up `healthcare.appointment.booked.v1` (see below); the rest are Milestone 2 additions
to `src/notification_service/consumer.py`.

## Kafka consumer

`src/notification_service/consumer.py` subscribes to `healthcare.appointment.booked.v1` via
`shared_py.events.EventConsumer` and, for each event, creates a `notifications` row directly
(channel `email`, `recipient_ref` = the event's `patient_id`, `template_id`
`appointment_booked`, `status` `SENT`) through its own async DB session — it does **not** go
through the FastAPI app or an HTTP call.

It is a deliberately separate process from `main.py`'s FastAPI app/lifespan for Milestone 0
simplicity (see [../../architecture/08-backend-architecture.md](../../architecture/08-backend-architecture.md)).
Run it with:

```bash
uv run --package notification-service python -m notification_service.consumer
```

Handler failures retry up to `EventConsumer`'s `max_retries` (default 3) before the raw message is
republished to `healthcare.appointment.booked.v1.dlq` — see
[../../architecture/11-observability.md](../../architecture/11-observability.md) for DLQ alerting.
Milestone 2 adds real per-channel retry/backoff on top of this and publishes
`healthcare.notification.delivery-failed.v1` on terminal failure.

## Run standalone

```bash
make dev SERVICE=notification-service     # FastAPI app (uvicorn), port 8000
make test SERVICE=notification-service    # unit + api + integration tests

# Kafka consumer — separate process, not started by `make dev`:
uv run --package notification-service python -m notification_service.consumer

# Migrations (from services/notification-service/):
uv run --package notification-service alembic upgrade head
```

`.env.example` lists every environment variable `Settings(BaseAppSettings)` reads; copy it to
`.env` for local runs outside Docker Compose.

## Events published

`healthcare.notification.delivery-failed.v1` — not yet published in Milestone 0 (no failure path
exists yet, since the send is a stub that always succeeds); wired up in Milestone 2.

## Testing

- `tests/test_health.py` — `/healthz` + `/readyz` against a real Testcontainers Postgres.
- `tests/api/test_notifications_api.py` — create + get via an httpx `AsyncClient` against the real
  FastAPI app.
- `tests/unit/test_consumer.py` — calls `consumer.handle_appointment_booked` directly with an
  in-memory `EventEnvelope`, no Kafka broker involved.

All three use `shared_py.testing.postgres_container` (via `tests/conftest.py`) rather than mocking
the database, per the testing pyramid in
[../../architecture/08-backend-architecture.md](../../architecture/08-backend-architecture.md).

## Troubleshooting / Runbook

Follow [../../runbooks/TEMPLATE.md](../../runbooks/TEMPLATE.md), particularly the "Messages
piling up in a DLQ topic" section — this service is the primary consumer surface where a
downstream provider outage (SMS gateway, WhatsApp Business API) shows up first. Not yet
actionable in Milestone 0 since there is no real provider integration to fail.
