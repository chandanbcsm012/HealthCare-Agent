# payment-service

**Status**: Milestone 0 skeleton — a real, runnable FastAPI service with a persisted `Payment`
entity, idempotent intent creation, and health/observability wiring, but no real UPI/card gateway
call, no invoices, and no refunds yet. Those land in Milestone 2. See
[../../milestones/roadmap.md](../../milestones/roadmap.md).

## Owns

Payment intents, UPI/card transactions, invoices, refunds. See
[../../architecture/03-data-flow/payment-flow.md](../../architecture/03-data-flow/payment-flow.md).

Milestone 0 implements only the `payments` table and the create-intent / get-by-id endpoints
below; `refunds` and `invoices` are modeled in the ERD but not yet migrated or exposed via API.

## Database

`payment_db` — see
[../../architecture/10-database-schema.md](../../architecture/10-database-schema.md#payment-service-payment_db).

Milestone 0 schema (`alembic/versions/0001_initial.py`):

| column           | type          | notes                                              |
|------------------|---------------|-----------------------------------------------------|
| `id`             | uuid, PK      | server-generated                                    |
| `appointment_id` | uuid          | indexed; no FK (own-database rule, see below)       |
| `amount`         | numeric(12,2) |                                                      |
| `currency`       | string(3)     | default `INR`                                       |
| `method`         | string(16)    | `upi` \| `card`                                     |
| `status`         | string(32)    | default `INITIATED`; no other transitions yet       |
| `idempotency_key`| string(255)   | unique, nullable — backs `Idempotency-Key` replay    |
| `created_at`     | timestamptz   | server default `now()`                              |

`transaction_ref` (the gateway's own dedup key for webhook replay safety) and the `refunds` /
`invoices` tables land in a Milestone 2 migration alongside real gateway integration.

## Depends on

`auth-service` (JWT verification only, via `shared_py.security.build_current_user_dependency`
against `AUTH_JWKS_URL`). Has **no outbound synchronous dependency on appointment-service** — it
only ever publishes events (`payment.completed`/`payment.failed`, Milestone 2+), keeping its
release cadence and blast radius fully independent. Cross-service data access is REST/events
only — this service never reads another service's database directly, and nothing here has a
foreign key into another service's tables (`appointment_id` is stored as an opaque UUID).

## Run standalone

```bash
make dev SERVICE=payment-service
make test SERVICE=payment-service
```

Local iteration without `make`:

```bash
cd services/payment-service
cp .env.example .env                        # then point DATABASE_URL at a real payment_db
uv run alembic upgrade head
uv run uvicorn payment_service.main:app --reload
```

## API summary

All routes require `Authorization: Bearer <JWT>` (verified against Auth Service's JWKS — see
[../../architecture/05-api-conventions.md](../../architecture/05-api-conventions.md)).

- `POST /api/v1/payments/intents` — body `{appointment_id, amount, currency, method}`. Requires an
  `Idempotency-Key` header. First request for a given key creates a `Payment` (`status=INITIATED`)
  and returns `201`; a repeated request with the same key returns the **same** payment, `200`, with
  no duplicate row created (verified in `tests/api/test_payments.py`).
- `GET /api/v1/payments/{id}` — `200` with the payment, or a `NOT_FOUND` error envelope (`404`) via
  `shared_py.errors.NotFoundError`.

Milestone 2 adds `POST /api/v1/payments/{id}/refunds` and invoice retrieval endpoints (see
[../../architecture/03-data-flow/payment-flow.md](../../architecture/03-data-flow/payment-flow.md)).

## Events published

Not yet wired up in Milestone 0 (no Kafka producer/outbox code exists yet — `infra/events/` is an
empty placeholder package). Milestone 2 adds the outbox-pattern producer emitting
`healthcare.payment.completed.v1`, `.failed.v1`, `.refunded.v1` — see
[../../architecture/04-event-catalog.md](../../architecture/04-event-catalog.md).

## Testing

`tests/api/test_health.py` (liveness) and `tests/api/test_payments.py` (create-intent,
create-again-with-same-idempotency-key, get-by-id found/not-found) run against a real Postgres via
`shared_py.testing.postgres_container` (Testcontainers) with the schema created straight from the
SQLAlchemy models (`Base.metadata.create_all`) — Alembic remains the source of truth for real
deployments. Auth is stubbed by overriding the `get_current_user` FastAPI dependency with a fake
`shared_py.security.TokenClaims`; no real JWTs are minted in tests.

## Troubleshooting / Runbook

Follow [../../runbooks/TEMPLATE.md](../../runbooks/TEMPLATE.md). Webhook idempotency (gateway
`transaction_ref` uniqueness) is the most important invariant to protect during any incident
response here — never manually replay a webhook without checking for an existing record first.
This lands with the Milestone 2 gateway integration; today the only idempotency invariant live is
the `Idempotency-Key` -> `payments.idempotency_key` unique constraint on intent creation.
