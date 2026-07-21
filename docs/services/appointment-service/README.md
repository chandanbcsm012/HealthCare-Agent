# appointment-service

**Status**: Milestone 0 — real, DB-backed skeleton. `appointments` table + idempotent
`POST`/`GET /api/v1/appointments`, health/observability wiring, Dockerfile, and tests are in
place. The booking saga itself — slot locking, payment orchestration, waitlists,
reschedule/cancel — is deferred to Milestone 2; see
[../../milestones/roadmap.md](../../milestones/roadmap.md) and
[../../architecture/03-data-flow/booking-flow.md](../../architecture/03-data-flow/booking-flow.md)
for what this service grows into.

## Owns

Booking, reschedule, cancellation, waitlists, Redis-backed slot locking, calendar integration,
and orchestration of the booking saga described in
[../../architecture/03-data-flow/booking-flow.md](../../architecture/03-data-flow/booking-flow.md).
Milestone 0 only implements the first step of that saga's happy path: creating the
`Appointment` row itself (`status=PENDING_PAYMENT`) — everything after that (Redis slot lock,
doctor-service availability check, payment-intent handoff, `payment.completed`/`.failed`
consumption, outbox-based event publishing, expiry sweep, refund path) lands in Milestone 2.

## Package layout

Python package: `appointment_service` (under `src/`). Follows the standard hexagonal layout in
[../../architecture/08-backend-architecture.md](../../architecture/08-backend-architecture.md):

```
services/appointment-service/
├── src/appointment_service/
│   ├── main.py                        # FastAPI app factory
│   ├── config.py                      # Settings(BaseAppSettings)
│   ├── api/v1/
│   │   ├── appointments_router.py     # POST/GET /api/v1/appointments, request/response schemas
│   │   └── dependencies.py            # get_current_user (shared_py JWT verification)
│   ├── domain/
│   │   ├── models.py                  # Appointment (plain Pydantic)
│   │   ├── repository.py              # AppointmentRepository Protocol
│   │   ├── services.py                # create_appointment (idempotency logic), get_appointment
│   │   └── exceptions.py              # DuplicateIdempotencyKeyError
│   └── infra/
│       ├── db/
│       │   ├── models.py              # AppointmentModel (SQLAlchemy)
│       │   ├── session.py             # async engine/session factory + get_db_session dependency
│       │   └── repository.py          # SqlAlchemyAppointmentRepository
│       ├── events/                    # placeholder — outbox/producer wiring lands Milestone 2
│       └── clients/                   # placeholder — doctor-service/lab-service HTTP clients, Milestone 2
├── alembic/                            # async env.py; versions/0001_initial.py creates `appointments`
├── tests/
│   ├── unit/                          # domain.services against a fake repository, no I/O
│   └── api/                           # httpx AsyncClient + real Testcontainers Postgres
├── Dockerfile
├── pyproject.toml
└── .env.example
```

## Database

`appointment_db` — see
[../../architecture/10-database-schema.md](../../architecture/10-database-schema.md#appointment-service-appointment_db).

Milestone 0 migrates only the `appointments` table (Alembic revision `0001_initial`):

| column            | type                     | notes                                     |
|-------------------|--------------------------|--------------------------------------------|
| `id`              | uuid, PK                 |                                              |
| `patient_id`      | uuid                     | indexed                                     |
| `family_member_id`| uuid, nullable           |                                              |
| `service_type`    | string                   | `"doctor"` \| `"lab"`                       |
| `provider_id`     | uuid                     | doctor_id or lab_center_id; indexed         |
| `scheduled_at`    | timestamptz              |                                              |
| `status`          | string                   | default `PENDING_PAYMENT`                   |
| `idempotency_key` | string, nullable, unique |                                              |
| `created_at`      | timestamptz              | server default `now()`                      |

`appointment_status_history` and `outbox_events` (also in the ERD) are added in a later migration
alongside the Milestone 2 saga — nothing writes status transitions or outbox rows yet.

## Depends on

`auth-service` (JWT verification via `shared_py.security.build_current_user_dependency` against
its JWKS endpoint), `doctor-service` and `lab-service` (slot/availability data, via REST —
integration lands in Milestone 2). Consumes `healthcare.payment.completed.v1` /
`healthcare.payment.failed.v1` (saga choreography, Milestone 2 — never calls payment-service
synchronously).

## Run standalone

```bash
make dev SERVICE=appointment-service
make test SERVICE=appointment-service
```

Tests require Docker (Testcontainers spins up a real `pgvector/pgvector:pg16` Postgres per test
session via `shared_py.testing.postgres_container`) — no mocked DB layer.

## API summary

See `/docs` (Swagger) once the service is running, or
[../../architecture/05-api-conventions.md](../../architecture/05-api-conventions.md).

- `POST /api/v1/appointments` — requires `Authorization: Bearer <JWT>`. Body: `patient_id`,
  `family_member_id` (optional), `service_type` (`"doctor"` \| `"lab"`), `provider_id`,
  `scheduled_at`. Accepts an optional `Idempotency-Key` header — **this is the one piece of real
  business logic in the Milestone 0 skeleton**: if a row already exists with that key, the
  *existing* appointment is returned with `200 OK` instead of creating a duplicate with `201
  Created`. Implemented in `domain.services.create_appointment`, and race-safe: two requests
  racing on a brand-new key both survive — the one that loses the DB's unique-constraint race is
  caught and re-reads the winning row rather than erroring or double-inserting.
- `GET /api/v1/appointments/{id}` — `200` with the appointment, or `404` (`shared_py.errors.NotFoundError`,
  standard error envelope) if it doesn't exist.

No list/reschedule/cancel/waitlist endpoints yet — Milestone 2.

## Events published

`healthcare.appointment.booked.v1`, `.rescheduled.v1`, `.cancelled.v1`, `.waitlisted.v1` — see
[../../architecture/04-event-catalog.md](../../architecture/04-event-catalog.md). **Not yet
implemented**: Milestone 0's create endpoint writes directly to the `appointments` table with no
outbox row and no producer wiring (`infra/events/` is a placeholder), since there is no state
transition to publish from yet — `PENDING_PAYMENT` is the initial state, not a transition. Outbox
+ producer wiring land in Milestone 2 alongside the first real transition (`payment.completed` ->
`CONFIRMED`).

## Troubleshooting / Runbook

Follow [../../runbooks/TEMPLATE.md](../../runbooks/TEMPLATE.md). Milestone 0 has no slot-lock TTL
sweep or refund path yet (there's no Redis lock or payment integration to sweep/refund) — the
stuck-`PENDING_PAYMENT` and late-`payment.completed` runbook sections in
[../../architecture/03-data-flow/booking-flow.md](../../architecture/03-data-flow/booking-flow.md#failure--compensation-paths)
apply starting Milestone 2.
