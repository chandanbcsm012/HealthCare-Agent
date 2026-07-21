# Database Schema (per service)

Each service owns its own database (see [ADR 0001](02-adr/0001-postgres-single-instance-many-databases.md))
and its own independent Alembic migration chain. These ERDs show the core entities scaffolded in
Milestone 1+; each service's own `docs/services/<name>/README.md` is the up-to-date source of
truth as its schema evolves.

## auth-service (`auth_db`)

```mermaid
erDiagram
    USERS ||--o{ FAMILY_MEMBERS : "has"
    USERS ||--o{ SESSIONS : "has"
    USERS }o--o{ ROLES : "has (via user_roles)"
    USERS {
        uuid id PK
        string phone_number UK
        string email UK
        string family_id
        timestamp created_at
    }
    FAMILY_MEMBERS {
        uuid id PK
        uuid user_id FK
        string relation
        string name
        date date_of_birth
    }
    SESSIONS {
        uuid id PK
        uuid user_id FK
        string refresh_token_hash
        timestamp expires_at
        timestamp revoked_at
    }
    ROLES {
        uuid id PK
        string name UK
    }
```

## doctor-service (`doctor_db`, pgvector enabled)

```mermaid
erDiagram
    HOSPITALS ||--o{ CLINICS : "has"
    CLINICS ||--o{ DOCTOR_CLINIC_ASSIGNMENTS : "has"
    DOCTORS ||--o{ DOCTOR_CLINIC_ASSIGNMENTS : "has"
    DOCTORS ||--o{ SCHEDULES : "has"
    SCHEDULES ||--o{ AVAILABILITY_SLOTS : "has"
    DOCTORS {
        uuid id PK
        string name
        string specialty
        string gender
        float rating
        vector embedding "pgvector, for semantic search"
    }
    HOSPITALS {
        uuid id PK
        string name
        string city
    }
    CLINICS {
        uuid id PK
        uuid hospital_id FK
        string address
        float latitude
        float longitude
    }
    SCHEDULES {
        uuid id PK
        uuid doctor_id FK
        uuid clinic_id FK
        string day_of_week
    }
    AVAILABILITY_SLOTS {
        uuid id PK
        uuid schedule_id FK
        timestamp starts_at
        timestamp ends_at
        boolean is_booked
    }
```

## lab-service (`lab_db`)

```mermaid
erDiagram
    LAB_CENTERS ||--o{ LAB_PACKAGES : "offers"
    LAB_PACKAGES ||--o{ PACKAGE_PRICING : "has"
    LAB_CENTERS ||--o{ LAB_AVAILABILITY_SLOTS : "has"
    LAB_CENTERS {
        uuid id PK
        string name
        string city
        boolean home_collection_available
    }
    LAB_PACKAGES {
        uuid id PK
        uuid lab_center_id FK
        string test_name
        string category
    }
    PACKAGE_PRICING {
        uuid id PK
        uuid package_id FK
        decimal price
        string currency
    }
    LAB_AVAILABILITY_SLOTS {
        uuid id PK
        uuid lab_center_id FK
        timestamp starts_at
        boolean is_home_collection
        boolean is_booked
    }
```

## appointment-service (`appointment_db`)

```mermaid
erDiagram
    APPOINTMENTS ||--o{ APPOINTMENT_STATUS_HISTORY : "has"
    APPOINTMENTS ||--o{ OUTBOX_EVENTS : "produces"
    APPOINTMENTS {
        uuid id PK
        uuid patient_id
        uuid family_member_id
        string service_type "doctor|lab"
        uuid provider_id "doctor_id or lab_center_id"
        timestamp scheduled_at
        string status
        string idempotency_key UK
    }
    APPOINTMENT_STATUS_HISTORY {
        uuid id PK
        uuid appointment_id FK
        string from_status
        string to_status
        timestamp changed_at
    }
    OUTBOX_EVENTS {
        uuid id PK
        string topic
        jsonb payload
        timestamp created_at
        timestamp published_at
    }
```

## payment-service (`payment_db`)

```mermaid
erDiagram
    PAYMENTS ||--o{ REFUNDS : "has"
    PAYMENTS ||--o{ INVOICES : "has"
    PAYMENTS ||--o{ OUTBOX_EVENTS : "produces"
    PAYMENTS {
        uuid id PK
        uuid appointment_id
        decimal amount
        string currency
        string method "upi|card"
        string status
        string transaction_ref UK
        string idempotency_key UK
    }
    REFUNDS {
        uuid id PK
        uuid payment_id FK
        decimal amount
        string reason
        string status
    }
    INVOICES {
        uuid id PK
        uuid payment_id FK
        string invoice_number UK
        jsonb line_items
    }
```

## ai-conversation-service (`ai_conversation_db`, pgvector enabled)

```mermaid
erDiagram
    CONVERSATIONS ||--o{ MESSAGES : "has"
    CONVERSATIONS ||--o{ LANGGRAPH_CHECKPOINTS : "has"
    CONVERSATIONS {
        uuid id PK
        uuid user_id
        timestamp created_at
    }
    MESSAGES {
        uuid id PK
        uuid conversation_id FK
        string role "user|assistant|tool"
        text content
        vector embedding "pgvector, for long-history semantic recall"
    }
    LANGGRAPH_CHECKPOINTS {
        string thread_id PK
        jsonb state
        timestamp updated_at
    }
```

## notification-service (`notification_db`)

```mermaid
erDiagram
    NOTIFICATIONS ||--o{ DELIVERY_ATTEMPTS : "has"
    NOTIFICATIONS {
        uuid id PK
        string channel "email|sms|whatsapp|push"
        string recipient_ref
        string template_id
        string status
    }
    DELIVERY_ATTEMPTS {
        uuid id PK
        uuid notification_id FK
        int attempt_number
        string outcome
        timestamp attempted_at
    }
```

## recommendation-service (`recommendation_db`, pgvector enabled)

```mermaid
erDiagram
    RECOMMENDATION_EVENTS ||--o{ RECOMMENDATION_ITEMS : "produces"
    RECOMMENDATION_EVENTS {
        uuid id PK
        uuid user_id
        string context_type "post_booking|search|proactive"
        timestamp created_at
    }
    RECOMMENDATION_ITEMS {
        uuid id PK
        uuid recommendation_event_id FK
        string item_type "doctor|lab_package|insurance"
        uuid item_ref
        float score
    }
```

## admin-portal-service (`admin_db`)

```mermaid
erDiagram
    ONBOARDING_REQUESTS ||--o{ ONBOARDING_DOCUMENTS : "has"
    ONBOARDING_REQUESTS {
        uuid id PK
        string entity_type "hospital|doctor|lab"
        string status
        jsonb submitted_data
    }
    ONBOARDING_DOCUMENTS {
        uuid id PK
        uuid onboarding_request_id FK
        string document_type
        string storage_url
    }
    PLATFORM_CONFIG {
        string key PK
        jsonb value
    }
```

## analytics-service (`analytics_db`)

Read-optimized projections built from consumed events (CQRS read side) — no writes originate
here from user actions.

```mermaid
erDiagram
    BOOKING_FACTS {
        uuid appointment_id PK
        date booking_date
        string service_type
        string status
        decimal revenue
    }
    CANCELLATION_FACTS {
        uuid appointment_id PK
        date cancellation_date
        string reason
    }
    UTILIZATION_DAILY {
        uuid provider_id
        date day
        int slots_available
        int slots_booked
    }
```
