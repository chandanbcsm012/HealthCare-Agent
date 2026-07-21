# payment-service

**Status**: Milestone 0 skeleton only — real UPI/card processing, invoices, and refunds land in
Milestone 2. See [../../milestones/roadmap.md](../../milestones/roadmap.md).

## Owns

Payment intents, UPI/card transactions, invoices, refunds. See
[../../architecture/03-data-flow/payment-flow.md](../../architecture/03-data-flow/payment-flow.md).

## Database

`payment_db` — see
[../../architecture/10-database-schema.md](../../architecture/10-database-schema.md#payment-service-payment_db).

## Depends on

`auth-service` (JWT verification). Has **no outbound synchronous dependency on
appointment-service** — it only ever publishes events (`payment.completed`/`payment.failed`),
keeping its release cadence and blast radius fully independent.

## Run standalone

```bash
make dev SERVICE=payment-service
make test SERVICE=payment-service
```

## API summary

`POST /api/v1/payments/intents` requires an `Idempotency-Key` header — see
[../../architecture/05-api-conventions.md](../../architecture/05-api-conventions.md).

## Events published

`healthcare.payment.completed.v1`, `.failed.v1`, `.refunded.v1` — see
[../../architecture/04-event-catalog.md](../../architecture/04-event-catalog.md).

## Troubleshooting / Runbook

Follow [../../runbooks/TEMPLATE.md](../../runbooks/TEMPLATE.md). Webhook idempotency (gateway
`transaction_ref` uniqueness) is the most important invariant to protect during any incident
response here — never manually replay a webhook without checking for an existing record first.
