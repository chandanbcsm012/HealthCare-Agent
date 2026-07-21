# Contributing

## Ownership model

Every service under `services/<name>/` is independently owned. There is **no shared business
logic** — the only cross-service code lives in `shared/shared-py` and `shared/shared-ts`, and it
is intentionally limited to technical infrastructure (see below). If you're contributing to a
single service:

- You may create/modify anything under `services/<your-service>/` and
  `docs/services/<your-service>/`.
- You may **read** `shared/shared-py`, `shared/shared-ts`, `docs/architecture/`, and other
  services' OpenAPI specs — but not modify them.
- If you believe `shared/` needs a change, open an issue/PR against `shared/` **separately** from
  your service PR. Shared changes are reviewed by the platform owners and, once merged, will
  trigger CI on every consuming service (see path filters in `.github/workflows/`).
- Cross-service data access is REST or Kafka events only — never reach into another service's
  database.

## What belongs in `shared/`

`shared/shared-py`: settings/config base class, structured logging + correlation ID middleware,
OpenTelemetry bootstrap, standard error envelope, event envelope + topic naming validation (no
domain payloads), health-check router factory, JWT **verification** dependency (not issuance),
pagination models, the LLM provider factory, the embedding provider factory, shared test
fixtures.

`shared/shared-ts`: the base API client, OpenAPI-generated TypeScript types (regenerate via
`make generate-types` — never hand-edit generated types), and design tokens.

**Never put in `shared/`**: domain models (`Doctor`, `Appointment`, `Payment`, ...), business
rules (slot-locking, cancellation windows, refund policy), or anything that couples two services'
release cadence together.

## Coding standards

- Python: `ruff` (lint + format) and `mypy --strict`, enforced by `_reusable-python-service.yml`.
- TypeScript: `eslint` + `prettier`, enforced by `_reusable-frontend.yml`.
- Every service must expose `/healthz`, `/readyz`, and `/metrics` (use
  `shared_py.health.build_health_router` and `shared_py.observability`).
- Every new REST endpoint follows `docs/architecture/05-api-conventions.md` (versioning,
  pagination, error envelope, correlation IDs).
- Every new Kafka-published event is added to `docs/architecture/04-event-catalog.md` in the same
  PR that introduces the producer.
- Commit messages: conventional-commit style (`feat(doctor-service): ...`,
  `fix(shared-py): ...`).

## Local verification before opening a PR

```bash
make lint
make test SERVICE=<your-service>          # or `make test` for everything
docker compose -f infra/docker-compose/docker-compose.yml config   # validates compose changes
kubectl kustomize infra/k8s/overlays/dev   # validates k8s manifest changes, no cluster needed
```
