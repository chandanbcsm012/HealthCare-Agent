# Event Catalog

## Naming convention

`healthcare.<bounded-context>.<event-name>.v<N>` — lowercase, dot-separated. Past tense for
domain facts (`appointment.booked`). `*.requested` naming for command-like events
(`notification.requested`). Version bumps only on breaking payload changes; additive optional
fields don't bump the version. Kafka message key = the aggregate ID (guarantees per-aggregate
ordering). Enforced at runtime by `shared_py.events.validate_topic_name`
(`^healthcare\.[a-z0-9-]+\.[a-z0-9-]+\.v\d+$`).

DLQ: after `max_retries` consumer failures, `shared_py.events.EventConsumer` republishes the raw
message to `<topic>.dlq` (see [11-observability.md](11-observability.md) for DLQ alerting).

No central schema registry yet (Milestone 0/1) — this document **is** the contract. A producer
adds/updates its row here in the same PR that introduces or changes the event.

## Catalog

| Topic | Producer | Consumers | Payload summary | Key |
|---|---|---|---|---|
| `healthcare.appointment.booked.v1` | appointment-service | notification, analytics, ai-conversation, recommendation | `appointment_id, patient_id, family_member_id, doctor_id\|lab_id, service_type, scheduled_at, location, status` | `appointment_id` |
| `healthcare.appointment.rescheduled.v1` | appointment-service | notification, analytics | `appointment_id, old_scheduled_at, new_scheduled_at, reason` | `appointment_id` |
| `healthcare.appointment.cancelled.v1` | appointment-service | notification, analytics, recommendation | `appointment_id, cancelled_by, reason, refund_eligible` | `appointment_id` |
| `healthcare.appointment.waitlisted.v1` | appointment-service | notification, recommendation | `appointment_id, doctor_id, requested_slot, position` | `appointment_id` |
| `healthcare.payment.completed.v1` | payment-service | appointment, notification, analytics | `payment_id, appointment_id, amount, currency, method, transaction_ref` | `payment_id` |
| `healthcare.payment.failed.v1` | payment-service | appointment, notification, analytics | `payment_id, appointment_id, amount, failure_reason` | `payment_id` |
| `healthcare.payment.refunded.v1` | payment-service | appointment, notification, analytics | `payment_id, appointment_id, refund_amount, reason` | `payment_id` |
| `healthcare.notification.requested.v1` | any service | notification-service | `channel, template_id, recipient_ref, context, priority` | `recipient_ref` |
| `healthcare.notification.delivery-failed.v1` | notification-service | analytics | `notification_id, channel, error, retry_count` | `notification_id` |
| `healthcare.doctor.availability-changed.v1` | doctor-service | appointment, recommendation, ai-conversation, analytics | `doctor_id, clinic_id, date, slots_added, slots_removed` | `doctor_id` |
| `healthcare.lab.availability-changed.v1` | lab-service | appointment, recommendation, analytics | `lab_center_id, date, slots_added, slots_removed` | `lab_center_id` |
| `healthcare.auth.user-registered.v1` | auth-service | notification, analytics, recommendation | `user_id, family_id, registered_at, channel` | `user_id` |
| `healthcare.auth.family-member-added.v1` | auth-service | notification, recommendation | `user_id, family_member_id, relation` | `family_member_id` |

## Adding a new event (checklist)

1. Confirm the topic name matches the naming convention (validated at publish time, but review
   before merge).
2. Add a row to the table above in the same PR.
3. Define the payload as a `pydantic.BaseModel` in the **producing** service (never in
   `shared_py`) and pass it as `EventEnvelope[YourPayload]`.
4. Add the topic to `infra/scripts/create-kafka-topics.sh` so `make up` provisions it.
5. If the event is consumed synchronously in a saga (like `payment.completed` in
   [03-data-flow/booking-flow.md](03-data-flow/booking-flow.md)), document the compensation path
   for the failure case alongside the happy path.
