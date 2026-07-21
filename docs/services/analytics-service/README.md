# analytics-service

**Status**: Milestone 0 — a real, working scaffold: one event-sourced fact table
(`booking_facts`), one aggregate query endpoint, and one Kafka consumer wired end-to-end to prove
the ingestion path. Full KPI-dashboard depth (revenue, utilization, cancellations, agent
performance, and the rest of the event catalog this service is a declared consumer of) lands in
Milestone 4. See [../../milestones/roadmap.md](../../milestones/roadmap.md).

Package name under `src/`: **`analytics_service`**.

## Owns

KPI dashboards: bookings, revenue, utilization, cancellations, agent performance. A CQRS read
side built entirely from consumed events — this service never receives writes directly from user
actions; every row in its database is derived from a Kafka event.

## Database

`analytics_db` — read-optimized projections, see
[../../architecture/10-database-schema.md](../../architecture/10-database-schema.md#analytics-service-analytics_db).

Milestone 0 maps one table end-to-end:

- `booking_facts` (`appointment_id` PK, `booking_date`, `service_type`, `status`, `revenue`) —
  domain entity in `src/analytics_service/domain/models.py` (`BookingFact`), ORM mapping in
  `src/analytics_service/infra/db/models.py` (`BookingFactModel`), migration in
  `alembic/versions/0001_initial.py`.

`cancellation_facts` and `utilization_daily` (see the ERD in the database-schema doc) are
scaffolded in the ERD but have no ORM model, migration, or consumer handler yet — they land in
Milestone 4 alongside `appointment.cancelled` / `doctor.availability-changed` /
`lab.availability-changed` handlers.

## API

`GET /api/v1/analytics/bookings` — total booking count plus a breakdown by status, computed with
a real `SELECT status, COUNT(*) FROM booking_facts GROUP BY status` query
(`src/analytics_service/api/v1/analytics_router.py`).

```json
{ "total_bookings": 3, "by_status": { "booked": 2, "cancelled": 1 } }
```

No auth requirement yet — the platform-wide RBAC/JWT-verification system isn't wired up in
Milestone 0. **TODO**: once `shared_py.security.build_current_user_dependency` /
`require_roles` land, gate this (and every future dashboard endpoint) behind
`platform_admin` / `hospital_admin` roles, since it exposes aggregate business data that shouldn't
be visible to patient-facing accounts.

`/healthz`, `/readyz` (checks Postgres connectivity with `SELECT 1`), `/metrics` are wired via
`shared_py.health` / `shared_py.observability` per
[../../architecture/05-api-conventions.md](../../architecture/05-api-conventions.md).

## Event consumption

Consumes essentially the entire event catalog per the platform-wide event catalog table
(`appointment.*`, `payment.*`, `notification.*`, `auth.*`, `doctor.*`, `lab.*`) — see
[../../architecture/04-event-catalog.md](../../architecture/04-event-catalog.md). Milestone 0
wires up exactly one of those topics end-to-end to prove the pattern:

- `healthcare.appointment.booked.v1` -> upserts a `booking_facts` row
  (`booking_date` = date part of the payload's `scheduled_at`, `status="booked"`, `revenue=0`).
  Real revenue linkage via `healthcare.payment.completed.v1` is a later milestone.

The consumer (`src/analytics_service/consumer.py`) is a **standalone process** — run via
`python -m analytics_service.consumer` (its own container/deployment) — and is **not** wired into
the FastAPI app's lifespan in `main.py`. Ingestion and query-serving scale and restart
independently; this also avoids retrofitting the app factory once the consumer subscribes to the
rest of the catalog in Milestone 4.

The handler function (`handle_appointment_booked`) is a plain `async def(bytes) -> None`,
independent of `shared_py.events.EventConsumer`, so it's unit-testable by calling it directly with
serialized `EventEnvelope` bytes (see `tests/unit/test_consumer.py`) without a broker.

## Depends on

No synchronous REST dependencies — every field this service serves comes from its own Kafka-fed
projections, never a live call to another service.

## Local development

```bash
make dev SERVICE=analytics-service     # infra deps + this service + frontend
make migrate SERVICE=analytics-service # alembic upgrade head against analytics_db
make test SERVICE=analytics-service
```

Copy `.env.example` to `.env` for local overrides. Tests use
`shared_py.testing.postgres_container` (Testcontainers) for a real Postgres per test — no mocked
DB layer — see `tests/conftest.py` for how the app/session/client fixtures point the process-wide
engine cache at the throwaway container.

## Troubleshooting / Runbook

Follow [../../runbooks/TEMPLATE.md](../../runbooks/TEMPLATE.md). Because this service is a pure
event consumer, most incidents trace back to consumer lag or a DLQ pile-up on one of the many
topics it subscribes to — check the consumer process's logs and Redpanda consumer-group lag
first, then `<topic>.dlq` (e.g. `healthcare.appointment.booked.v1.dlq`) for poison messages.
