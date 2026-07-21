# Data Flow: Payment Processing

```mermaid
sequenceDiagram
    actor User
    participant FE as Frontend
    participant Pay as payment-service
    participant Gateway as UPI/Card Gateway (external)
    participant Kafka
    participant Appt as appointment-service
    participant Notif as notification-service
    participant Analytics as analytics-service

    FE->>Pay: POST /api/v1/payments/intents { appointment_id, amount, method }
    Pay->>Pay: create Payment row (status=INITIATED) + outbox row
    Pay->>Gateway: create payment session (UPI intent / card auth)
    Gateway-->>Pay: webhook or client SDK callback
    Pay->>Pay: verify signature, update Payment (status=COMPLETED|FAILED) + outbox row

    alt payment succeeded
        Pay-->>Kafka: healthcare.payment.completed.v1
        Kafka-->>Appt: consume -> confirm booking
        Kafka-->>Notif: consume -> send receipt/invoice
        Kafka-->>Analytics: consume -> revenue KPI update
    else payment failed
        Pay-->>Kafka: healthcare.payment.failed.v1
        Kafka-->>Appt: consume -> release slot lock
        Kafka-->>Notif: consume -> send failure notice + retry link
        Kafka-->>Analytics: consume -> failure-rate KPI update
    end

    Note over Pay: Refunds follow the same outbox+event pattern:<br/>POST /api/v1/payments/{id}/refunds emits<br/>healthcare.payment.refunded.v1
```

## Idempotency & webhook safety

- Gateway webhooks are verified by signature and deduplicated by the gateway's own transaction
  reference (`transaction_ref`), stored with a unique constraint in `payment_db` — a replayed
  webhook is a no-op, not a double-credit.
- `POST /api/v1/payments/intents` requires an `Idempotency-Key` header, same convention as
  Appointment Service (see [05-api-conventions.md](../05-api-conventions.md)).
- Payment Service never calls Appointment Service synchronously to "confirm" a booking — it only
  ever emits events. This means Payment Service has zero outbound dependencies on other domain
  services, which keeps its release cadence and blast radius fully independent (a Payment Service
  incident cannot directly break Appointment's read/write path).
