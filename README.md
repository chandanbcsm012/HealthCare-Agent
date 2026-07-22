# AI-Appointment — Agentic AI Doctor & Lab Appointment Platform

A production-grade, microservices-based healthcare platform (India) for finding doctors, booking
doctor/lab appointments, and interacting with an AI conversational assistant. Built as an
independently-owned-service monorepo so each bounded context can be developed, tested, deployed,
and scaled on its own.

> **Status**: Milestone 0 — Foundation. The platform skeleton, shared libraries, local dev
> infrastructure, CI/CD templates, and full architecture documentation are in place. Business
> logic is being built out service-by-service per
> [docs/milestones/roadmap.md](docs/milestones/roadmap.md).

## Repository layout

```
services/<name>/       One FastAPI microservice per bounded context. Owns its own source,
                        SQLAlchemy models, Alembic migrations, tests, Dockerfile, and CI caller.
shared/shared-py/       Cross-cutting Python infrastructure (config, logging, observability,
                        error envelopes, event envelopes, health checks, JWT verification,
                        pagination, LLM/embedding provider factories, test fixtures).
                        NO domain models or business rules live here.
shared/shared-ts/       Cross-cutting frontend infrastructure (API client, generated OpenAPI
                        types, design tokens). NO page components or business-logic hooks.
frontend/               Next.js (App Router) application — chat-first booking UX, dashboards,
                        doctor/lab search, admin UI.
infra/                  Docker Compose (local dev), Kubernetes/Kustomize manifests, Traefik
                        gateway config, observability stack config, dev scripts.
docs/                   Architecture docs, ADRs, per-service docs, milestone roadmap, production
                        readiness checklist, parallel-agent development plan.
.github/workflows/      Reusable CI templates + one thin caller workflow per service/frontend.
```

See [docs/architecture/00-overview.md](docs/architecture/00-overview.md) for the full system
architecture and [docs/milestones/parallel-agent-plan.md](docs/milestones/parallel-agent-plan.md)
for how work is parallelized across independently-owned agents/teams.

## Prerequisites

- [uv](https://docs.astral.sh/uv/) ≥ 0.11 (Python package/workspace manager)
- [pnpm](https://pnpm.io/) ≥ 9 (`npm install -g pnpm`)
- Docker ≥ 24 with Docker Compose v2
- (Optional) `kubectl` + `kustomize` to render/validate Kubernetes manifests locally

## Quick start (local development)

```bash
# 0. (optional) copy the root env example and adjust any host ports that clash with something
#    already running on your machine — every variable already has a default, so this step can
#    be skipped entirely on a clean machine
cp .env.example .env

# 1. Install Python deps for the whole workspace (uv workspace: one lockfile, per-service installs)
make sync

# 2. Install frontend deps
pnpm install

# 3. Start the core stack: Postgres+pgvector, Redis, Redpanda, Ollama, Traefik, all services, frontend
make up

# 4. (first time only) pull the local LLM + embedding models into the Ollama volume
make setup-ollama

# 5. Apply database migrations for every service
for s in auth-service doctor-service lab-service appointment-service ai-conversation-service \
         notification-service payment-service recommendation-service admin-portal-service analytics-service; do
  make migrate SERVICE=$s
done
```

- Frontend: http://localhost:13000
- Traefik gateway: http://localhost:8880 (dashboard at http://localhost:18080)
- Any service's OpenAPI docs: `http://localhost:8880/api/<service>/docs` (via gateway) or directly
  on its container port — see [docs/architecture/05-api-conventions.md](docs/architecture/05-api-conventions.md)
- Observability stack (Grafana/Prometheus/Loki/Jaeger): `make up-observability`, then Grafana at
  http://localhost:13001

All host-side ports are overridable via environment variables (`POSTGRES_HOST_PORT`,
`REDIS_HOST_PORT`, `TRAEFIK_HTTP_HOST_PORT`, `FRONTEND_HOST_PORT`, ...) if these defaults clash
with something else already running on your machine — see the `ports:` sections in
[infra/docker-compose/docker-compose.yml](infra/docker-compose/docker-compose.yml) and
[infra/docker-compose/docker-compose.observability.yml](infra/docker-compose/docker-compose.observability.yml)
for the full list.

### Inner loop for a single service

```bash
make dev SERVICE=doctor-service   # infra deps + one service + frontend
make test SERVICE=doctor-service
make logs SERVICE=doctor-service
```

## Tech stack

AI: LangGraph, LangChain, MCP, A2A, Ollama (local default) / OpenAI / Gemini / Azure OpenAI
(config-gated). Backend: FastAPI, SQLAlchemy, Alembic, Pydantic v2, Redis, Celery, Kafka
(Redpanda locally), PostgreSQL + PGVector, Traefik. Frontend: Next.js, TypeScript, Tailwind,
Shadcn UI, React Query, Zod, Socket.io. Observability: OpenTelemetry, Prometheus, Grafana, Loki,
Jaeger. See [docs/architecture/08-backend-architecture.md](docs/architecture/08-backend-architecture.md)
and [docs/architecture/07-frontend-architecture.md](docs/architecture/07-frontend-architecture.md).

## Contributing

Each service is independently owned. See [CONTRIBUTING.md](CONTRIBUTING.md) for path-ownership
rules, the `shared/` change process, and coding standards.
