# Production Readiness Checklist

Tracked per service (each service's own README links back here) and rolled up here for a
platform-wide view. Check items apply at the point a service is proposed for production traffic,
not at scaffold time — Milestone 0 intentionally leaves nearly all of this unchecked.

## Architecture & code

- [ ] Hexagonal layout followed (`domain/` has no framework imports)
- [ ] No direct cross-service database access anywhere in the codebase
- [ ] All state-mutating endpoints support `Idempotency-Key`
- [ ] Outbox pattern used for every event-publishing state transition
- [ ] Circuit breaker + bounded retry on every synchronous cross-service HTTP call
- [ ] `mypy --strict` and `ruff` clean (Python) / `tsc --noEmit` and `eslint` clean (frontend)

## Data

- [ ] Alembic migrations are reversible (`downgrade` implemented, not just `upgrade`)
- [ ] Encryption at rest enabled on the production database
- [ ] Data retention policy documented per table holding personal/health data
- [ ] Backups configured with a tested restore procedure

## Security

- [ ] All endpoints requiring auth verified against real JWKS, not a stub
- [ ] RBAC roles enforced on every admin/privileged route
- [ ] Secrets sourced from Kubernetes Secrets / a secrets manager, never baked into images
- [ ] Dependency + container image scanning wired into CI
- [ ] Rate limiting on public/unauthenticated endpoints
- [ ] DPDP-relevant consent flows implemented where health data is shared with a third party

## Observability

- [ ] `/healthz`, `/readyz`, `/metrics` all real (readiness actually checks DB/Redis/Kafka)
- [ ] Traces visible end-to-end across at least one real cross-service call path
- [ ] Structured logs correlate to traces via `correlation_id`/`trace_id`
- [ ] Grafana dashboard exists for the service's RED metrics
- [ ] DLQ topics have a non-zero-message alert

## Testing

- [ ] Unit, integration, and API test suites all green in CI
- [ ] Contract tests (OpenAPI schema snapshot) catch breaking changes before merge
- [ ] Load test performed and p99 latency target met (see
      [architecture/11-observability.md](architecture/11-observability.md) SLO targets)
- [ ] At least one chaos scenario exercised (dependency down, slow network, pod kill)

## Deployment

- [ ] `infra/k8s/base/<service>` renders cleanly via `kubectl kustomize`
- [ ] HPA thresholds set from real load data, not defaults
- [ ] PodDisruptionBudget configured
- [ ] Rolling deployment verified; blue/green or canary path documented if used
- [ ] Runbook exists ([runbooks/TEMPLATE.md](runbooks/TEMPLATE.md)) covering common incident
      scenarios for this service

## Documentation

- [ ] `docs/services/<name>/README.md` covers architecture, API summary, schema, troubleshooting,
      runbook
- [ ] Environment variables documented in `.env.example` with no real secrets
- [ ] Deployment guide accurate for the current Kustomize overlays
