# Data Flow: Standard Doctor Appointment Booking (Saga)

The booking flow is a choreographed saga: Appointment Service holds a short-lived slot lock in
Redis, waits for a payment outcome event, and either confirms or releases the slot. No service
calls Payment synchronously — this keeps Appointment and Payment independently deployable.

```mermaid
sequenceDiagram
    actor User
    participant FE as Frontend
    participant Appt as appointment-service
    participant Doc as doctor-service
    participant Redis
    participant Kafka
    participant Pay as payment-service
    participant Notif as notification-service

    User->>FE: Selects doctor + slot
    FE->>Appt: POST /api/v1/appointments (idempotency-key)
    Appt->>Doc: GET /api/v1/doctors/{id}/availability
    Doc-->>Appt: slot still open
    Appt->>Redis: SETNX slot-lock:{doctor_id}:{slot} (TTL 5m)
    Redis-->>Appt: lock acquired
    Appt->>Appt: create Appointment row (status=PENDING_PAYMENT) + outbox row
    Appt-->>FE: 201 { appointment_id, status: PENDING_PAYMENT, payment_intent }
    FE->>Pay: POST /api/v1/payments/intents (appointment_id)
    Pay-->>FE: payment UI (UPI/card)
    User->>Pay: completes payment
    Pay->>Pay: create Payment row + outbox row
    Pay-->>Kafka: healthcare.payment.completed.v1
    Kafka-->>Appt: consume payment.completed
    Appt->>Appt: status -> CONFIRMED
    Appt-->>Kafka: healthcare.appointment.booked.v1
    Kafka-->>Notif: consume appointment.booked
    Notif->>User: SMS/WhatsApp/email/push confirmation + reminder scheduled
    Kafka-->>FE: Socket.io push (via notification-service or a dedicated realtime gateway)
```

## Failure / compensation paths

- **Payment fails** (`healthcare.payment.failed.v1`): Appointment Service releases the Redis
  slot-lock, sets status to `PAYMENT_FAILED`, and emits nothing further (no booking event was
  ever published, so no compensation is needed downstream).
- **Slot lock expires before payment completes** (TTL 5 minutes): Appointment Service's own
  background sweep marks the appointment `EXPIRED`; if a late `payment.completed` arrives after
  expiry, Appointment Service auto-triggers a refund request rather than double-booking the slot.
- **Idempotency**: `POST /api/v1/appointments` requires an `Idempotency-Key` header (per
  [05-api-conventions.md](../05-api-conventions.md)); replaying the same key returns the original
  appointment rather than creating a duplicate.
- **Outbox pattern**: both Appointment's and Payment's state transitions and their corresponding
  event publish happen in the same DB transaction (write to an `outbox` table), with a relay
  process reading the outbox and publishing to Kafka — this is what prevents "DB updated but
  event never published" or vice versa.
