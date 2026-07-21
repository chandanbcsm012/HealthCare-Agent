# System Architecture Overview

## What this platform is

A microservices-based, event-driven healthcare platform for India: find doctors, book
doctor/lab appointments, manage family members, chat with an AI assistant that can plan and
execute bookings, and receive reminders/notifications across channels. Designed to the
engineering standard of Practo/Apollo/Tata 1mg/MediBuddy-class products, targeting 10M+ users.

## Architectural style

- **Microservices + DDD**: one service per bounded context (see
  [01-bounded-contexts.md](01-bounded-contexts.md)), each owning its own database/schema, its
  own FastAPI app, and its own release cadence. No shared business logic — see
  [../../CONTRIBUTING.md](../../CONTRIBUTING.md) for the `shared/` boundary.
- **Hexagonal architecture per service**: domain logic is isolated from FastAPI routers (driving
  adapters) and SQLAlchemy/Kafka/HTTP clients (driven adapters), so business rules are testable
  without a running database or broker.
- **Event-driven backbone**: Kafka-protocol (Redpanda locally) carries facts between services
  (`appointment.booked`, `payment.completed`, ...) — see
  [04-event-catalog.md](04-event-catalog.md). REST is used for synchronous request/response;
  events are used for cross-service side effects and eventual consistency.
- **Saga pattern** for the booking flow: Appointment Service orchestrates
  slot-lock → payment → confirmation as a choreographed saga (via events), with compensating
  actions (slot release, refund) on failure — detailed in
  [03-data-flow/booking-flow.md](03-data-flow/booking-flow.md).
- **Outbox pattern**: each service that publishes events writes them to a local `outbox` table in
  the same transaction as its state change, with a relay process publishing to Kafka — avoiding
  dual-write inconsistency between a service's own DB and the broker. (Implemented per-service in
  Milestone 1+; the pattern is documented here so every service agent applies it consistently.)
- **CQRS where useful**: Analytics Service maintains read-optimized projections built from other
  services' events rather than querying their databases directly.
- **API Gateway / BFF**: Traefik fronts all services; the Next.js frontend calls a consistent
  `/api/<service>/v1/...` surface. A dedicated BFF layer (aggregation/orchestration for the
  frontend) is a Milestone 4+ concern if per-service calls prove insufficient.

## Service dependency graph

See [01-bounded-contexts.md](01-bounded-contexts.md) for the full Mermaid graph and the
milestone sequencing rationale in [../milestones/roadmap.md](../milestones/roadmap.md).

## Cross-cutting concerns (own their own doc)

| Concern | Doc |
|---|---|
| REST conventions, pagination, error shape | [05-api-conventions.md](05-api-conventions.md) |
| AuthN/AuthZ, JWT/JWKS, RBAC, DPDP considerations | [06-security-model.md](06-security-model.md) |
| Frontend app architecture | [07-frontend-architecture.md](07-frontend-architecture.md) |
| Backend service internal architecture (hexagonal layout) | [08-backend-architecture.md](08-backend-architecture.md) |
| AI Conversation Service's LangGraph workflow | [09-langgraph-workflows.md](09-langgraph-workflows.md) |
| Per-service database schemas (ERDs) | [10-database-schema.md](10-database-schema.md) |
| Observability stack (traces/metrics/logs) | [11-observability.md](11-observability.md) |
| Key UX flows and wireframes | [12-ux-flows.md](12-ux-flows.md) |
| Architecture Decision Records | [02-adr/](02-adr/) |

## Tech stack summary

AI: LangGraph, LangChain, MCP, A2A, LLM Provider Factory (Ollama live locally; OpenAI/Gemini/Azure
OpenAI config-gated), Embedding Factory (Ollama, OpenAI, Gemini, Sentence-Transformers,
HuggingFace). Backend: FastAPI, SQLAlchemy (async), Alembic, Pydantic v2, Redis, Celery, Kafka
(Redpanda locally), PostgreSQL 16 + PGVector, Traefik, OpenTelemetry, Prometheus, Grafana, Loki,
Jaeger. Frontend: Next.js (App Router), TypeScript, Tailwind, Shadcn UI, React Query, React Hook
Form + Zod, Framer Motion, Recharts, Socket.io, PWA. Platform: uv (Python workspace), pnpm +
Turborepo (JS workspace), Docker Compose (local), Kubernetes + Kustomize (production-ready
manifests), GitHub Actions (reusable workflow templates).

## Where to start reading

New to the repo? Read this file, then
[01-bounded-contexts.md](01-bounded-contexts.md) for what each service owns, then
[../milestones/roadmap.md](../milestones/roadmap.md) for what's built vs. planned, then
[../milestones/parallel-agent-plan.md](../milestones/parallel-agent-plan.md) if you're about to
build a service.
