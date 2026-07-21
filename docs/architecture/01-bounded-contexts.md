# Bounded Contexts & Service Dependency Graph

## Services

| Service | Owns | Database | Depends on (sync REST) | Consumes (events) |
|---|---|---|---|---|
| **auth-service** | Users, family members, sessions, RBAC roles, JWT issuance + JWKS | `auth_db` | — | — |
| **doctor-service** | Doctors, hospitals, clinics, schedules, availability, search (+ PGVector semantic search) | `doctor_db` | auth (verify JWT) | — |
| **lab-service** | Lab centers, diagnostic packages, pricing, home collection, availability | `lab_db` | auth | — |
| **appointment-service** | Booking, reschedule, cancellation, waitlists, slot locking, calendar integration, booking saga orchestration | `appointment_db` | auth, doctor, lab | `payment.completed`, `payment.failed` |
| **ai-conversation-service** | LangGraph conversation orchestration, memory, intent detection, tool calling, MCP tool server | `ai_conversation_db` (+PGVector) | auth, doctor, lab, appointment, recommendation | `appointment.booked`, `appointment.cancelled` |
| **notification-service** | Email/SMS/WhatsApp/push delivery, reminders, retries, DLQ inspection | `notification_db` | auth (recipient lookup) | `appointment.*`, `payment.*`, `auth.user-registered`, `notification.requested` |
| **payment-service** | UPI/card payments, invoices, refunds, transactions | `payment_db` | auth, appointment | — |
| **recommendation-service** | Nearby hospitals, doctor recommendations, alternative slots, health packages, insurance suggestions | `recommendation_db` (+PGVector) | doctor, lab, appointment | `appointment.*`, `doctor.availability-changed`, `lab.availability-changed` |
| **admin-portal-service** | Hospital/doctor/lab onboarding, pricing management, platform configuration | `admin_db` | auth, doctor, lab | — |
| **analytics-service** | KPI dashboards: bookings, revenue, utilization, cancellations, agent performance | `analytics_db` | — (reads via events, not REST) | all domain events (`appointment.*`, `payment.*`, `notification.*`, `auth.*`, `doctor.*`, `lab.*`) |
| **frontend** | Next.js app: chat, search, booking, dashboards, admin UI | — | all services via Traefik | WebSocket/Socket.io for live updates |

`platform-infra` (this Milestone 0 output) isn't a runtime service — it's `shared/`, `infra/`,
`docs/`, and CI templates.

## Dependency graph

```mermaid
graph TD
    Auth[auth-service]
    Doctor[doctor-service]
    Lab[lab-service]
    Appointment[appointment-service]
    Payment[payment-service]
    Notification[notification-service]
    AI[ai-conversation-service]
    Recommendation[recommendation-service]
    Admin[admin-portal-service]
    Analytics[analytics-service]
    Frontend[frontend]

    Doctor -->|verify JWT| Auth
    Lab -->|verify JWT| Auth
    Appointment -->|verify JWT| Auth
    Appointment -->|slot data| Doctor
    Appointment -->|slot data| Lab
    Payment -->|verify JWT| Auth
    Payment -->|confirm booking| Appointment
    Admin -->|verify JWT| Auth
    Admin -->|onboarding| Doctor
    Admin -->|onboarding| Lab
    AI -->|verify JWT| Auth
    AI -->|tool calls| Doctor
    AI -->|tool calls| Lab
    AI -->|tool calls| Appointment
    AI -->|tool calls| Recommendation
    Recommendation -->|catalog data| Doctor
    Recommendation -->|catalog data| Lab
    Recommendation -->|catalog data| Appointment

    Appointment -.->|appointment.*| Notification
    Payment -.->|payment.*| Notification
    Auth -.->|auth.user-registered| Notification
    Appointment -.->|appointment.*| Analytics
    Payment -.->|payment.*| Analytics
    Notification -.->|notification.*| Analytics
    Doctor -.->|doctor.availability-changed| Analytics
    Appointment -.->|appointment.*| Recommendation
    Doctor -.->|doctor.availability-changed| Recommendation
    Lab -.->|lab.availability-changed| Recommendation
    Appointment -.->|appointment.*| AI

    Frontend --> Auth
    Frontend --> Doctor
    Frontend --> Lab
    Frontend --> Appointment
    Frontend --> Payment
    Frontend --> AI
    Frontend --> Recommendation
    Frontend --> Admin
    Frontend --> Analytics

    classDef sync stroke:#4f46e5,stroke-width:2px;
    classDef async stroke-dasharray: 4 3;
```

Solid arrows = synchronous REST. Dashed arrows = asynchronous Kafka events.

## Why this shape

- **Auth is the only service every other service has a hard sync dependency on** (JWT
  verification via JWKS) — it must exist first, but verification is stateless/cacheable
  (`shared_py.security`), so it's a light dependency, not a chatty one.
- **Doctor and Lab have no dependencies on each other** — fully parallelizable.
- **Appointment depends on Doctor+Lab for slot data but not the reverse** — Doctor/Lab don't know
  appointments exist; they only publish `*.availability-changed` events.
- **Payment depends on Appointment** (to confirm/release a booking) but Appointment does not call
  Payment synchronously — it publishes nothing and instead *waits* for `payment.completed` /
  `payment.failed` events (saga choreography), keeping the two services decoupled and
  independently deployable.
- **AI Conversation is a consumer of everyone's REST APIs** (via MCP tool wrappers) plus
  Appointment's events (to narrate confirmations back into chat) — it has no downstream
  dependents, so it can be built last among the "core" services without blocking anything.
- **Recommendation and Analytics are pure event consumers** of the booking/catalog domain — they
  can be built any time after the event catalog is frozen, without needing the producing services
  to be feature-complete.

See [../milestones/roadmap.md](../milestones/roadmap.md) for how this graph maps to build order.
