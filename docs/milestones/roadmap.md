# Milestone Roadmap

Foundation → Core Services → AI Capabilities → Integrations → Production Hardening →
Enterprise Scale. Each milestone lists the services/agents active, what they depend on, and what
can run in parallel — see [parallel-agent-plan.md](parallel-agent-plan.md) for how work is
actually assigned/executed within a milestone.

## Milestone 0 — Foundation (this delivery)

**Status: complete.** Monorepo scaffold, `shared/shared-py` + `shared/shared-ts` (fully
implemented and tested), all architecture documentation, Docker Compose (core + observability),
Kubernetes/Kustomize base manifests, reusable CI/CD templates, and a real (business-logic-light)
FastAPI skeleton for each of the 10 backend services plus a Next.js skeleton for the frontend.

## Milestone 1 — Core: Identity & Catalog

**Services**: auth-service (to real JWT issuance + JWKS + RBAC + family members), doctor-service,
lab-service (full CRUD, search, availability).
**Depends on**: M0's shared-py/shared-ts contracts, event catalog, API conventions.
**Parallelizable**: Doctor and Lab have zero dependency on each other — build simultaneously.
Auth should land first (or at minimum, its JWKS contract) since everything downstream needs real
JWT verification, not the stubbed skeleton from M0.

## Milestone 2 — Core: Booking Flow

**Services**: appointment-service (booking/reschedule/cancel/waitlist/slot-locking/saga
orchestration), payment-service (UPI/card/invoices/refunds), notification-service
(email/SMS/WhatsApp/push/reminders/DLQ).
**Depends on**: M1's Doctor/Lab APIs (slot data) and Auth (identity); the event catalog entries
for `appointment.*`/`payment.*`/`notification.*` are already frozen from M0.
**Parallelizable**: once the REST/event contracts are frozen, Payment and Notification can be
built in parallel with Appointment — neither needs the others feature-complete, only the
documented schemas and a running Redpanda topic to develop against.

## Milestone 3 — AI Capabilities

**Services**: ai-conversation-service (LangGraph graph per
[../architecture/09-langgraph-workflows.md](../architecture/09-langgraph-workflows.md), MCP tool
server, memory/checkpointing).
**Depends on**: stable REST contracts from Auth, Doctor, Lab, Appointment (M1/M2).
**Parallelizable**: frontend's chat UI can start against contract stubs/mocks in parallel with
this milestone rather than waiting for it to finish.

## Milestone 4 — Integrations & Intelligence

**Services**: recommendation-service, analytics-service, admin-portal-service backend, frontend
feature-complete (all screens in
[../architecture/12-ux-flows.md](../architecture/12-ux-flows.md)).
**Depends on**: Doctor/Lab/Appointment data + events (Recommendation, Analytics); stable Doctor/Lab
APIs (Admin Portal).
**Parallelizable**: all four are independent of each other — fully parallel.

## Milestone 5 — Production Hardening

**Scope**: all 10 services + platform/infra, cross-cutting. Security scanning (dependency +
container image scanning in CI), load testing (Locust/k6) and chaos testing scenarios per
service, full OpenTelemetry coverage + Grafana SLO dashboards + DLQ alerting, rate
limiting/circuit breakers on every synchronous cross-service call, Kubernetes HPA/PodDisruption
Budget tuning from real load data, secrets management hardening, DPDP compliance items from
[../architecture/06-security-model.md](../architecture/06-security-model.md), the full production
readiness checklist ([../production-readiness-checklist.md](../production-readiness-checklist.md)).
**Depends on**: M1-M4 functionally complete.

## Milestone 6 — Enterprise Scale

**Scope**: multi-region deployment, Postgres read replicas per service, Kafka partition scaling
for 10M-user event volume, live OpenAI/Gemini/Azure OpenAI adapters exercised with real traffic
(beyond the config-gated Milestone 0 wiring), multi-agent A2A orchestration between
ai-conversation-service and external partner systems (insurance, hospital EMRs), a ClickHouse (or
similar) warehouse behind analytics-service for historical KPI queries at scale, blue/green and
canary deployment automation.
**Depends on**: Milestone 5 complete and load-tested.

## Sequencing rules (why this order, not another)

1. **Auth must exist (at minimum its JWKS contract) before any service enforces real authz** —
   every other service's `shared_py.security` dependency needs a real JWKS endpoint to verify
   against.
2. **Doctor + Lab before Appointment** — Appointment needs real slot/availability data to book
   against.
3. **Appointment + Payment + Notification event contracts before AI Conversation,
   Recommendation, and Analytics consume them** — those three are pure event/API consumers and
   would otherwise be integrating against a moving target.
4. **Frontend is not gated by the backend sequence** — it can build against generated
   `shared-ts` types and mocked contracts from Milestone 0 onward, catching up to real APIs as
   each milestone lands.
