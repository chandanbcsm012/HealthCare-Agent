# appointment-service

**Status**: Milestone 0 skeleton only — booking saga, slot locking, reschedule/cancel/waitlist
land in Milestone 2. See [../../milestones/roadmap.md](../../milestones/roadmap.md).

## Owns

Booking, reschedule, cancellation, waitlists, Redis-backed slot locking, calendar integration,
and orchestration of the booking saga described in
[../../architecture/03-data-flow/booking-flow.md](../../architecture/03-data-flow/booking-flow.md).

## Database

`appointment_db` — see
[../../architecture/10-database-schema.md](../../architecture/10-database-schema.md#appointment-service-appointment_db).

## Depends on

`auth-service` (JWT verification), `doctor-service` and `lab-service` (slot/availability data, via
REST). Consumes `healthcare.payment.completed.v1` / `healthcare.payment.failed.v1` (saga
choreography — never calls payment-service synchronously).

## Run standalone

```bash
make dev SERVICE=appointment-service
make test SERVICE=appointment-service
```

## API summary

See `/docs` (Swagger) once the service is running, or
[../../architecture/05-api-conventions.md](../../architecture/05-api-conventions.md). Note the
`Idempotency-Key` requirement on `POST /api/v1/appointments`.

## Events published

`healthcare.appointment.booked.v1`, `.rescheduled.v1`, `.cancelled.v1`, `.waitlisted.v1` — see
[../../architecture/04-event-catalog.md](../../architecture/04-event-catalog.md).

## Troubleshooting / Runbook

Follow [../../runbooks/TEMPLATE.md](../../runbooks/TEMPLATE.md). Pay particular attention to
stuck `PENDING_PAYMENT` appointments (slot-lock TTL expiry sweep) and late `payment.completed`
events arriving after expiry (auto-refund path) — see the booking-flow doc's failure/compensation
section.
