# Runbook: `<service-name>`

Copy this template into `docs/services/<service-name>/README.md#runbook` (or a linked
`runbook.md` alongside it) and fill in the service-specific detail. Keep it accurate — a runbook
that lies is worse than no runbook.

## Service summary

- **Owns**: (data/domain this service is authoritative for)
- **Database**: `<name>_db`
- **Depends on (sync)**: (other services called via REST)
- **Depends on (async)**: (Kafka topics consumed)
- **Produces**: (Kafka topics published)

## Health signals

- `/healthz`, `/readyz`, `/metrics` endpoints — what a failing `/readyz` check actually means for
  this service (which dependency is unreachable).
- Grafana dashboard link (once provisioned).
- Key log lines to grep for during an incident (e.g. `event_sent_to_dlq`,
  `jwt_verification_failed`).

## Common incidents

### Service failing readiness checks

1. Check `docker compose ps` / `kubectl get pods` for the service and its dependencies.
2. Check `/readyz` response body — it reports per-dependency pass/fail
   (`shared_py.health.build_health_router`).
3. Check the dependency's own health (DB, Redis, Kafka) before assuming this service is at fault.

### Messages piling up in a DLQ topic

1. Check `<topic>.dlq` message count in Redpanda Console.
2. Pull a sample message, replay the handler locally against it to find the root cause (bad
   payload shape vs. a transient dependency outage during the original processing window).
3. Fix forward, then decide: replay the DLQ messages (if safe/idempotent) or discard with a
   documented reason.

### Elevated error rate on a specific endpoint

1. Correlate the Grafana RED-metrics spike with a trace in Jaeger for a representative failing
   request.
2. Check recent deploys (this service's own git log / image tag change) around the spike's start
   time.
3. Roll back if a recent deploy correlates; otherwise check the correlated trace's downstream
   spans for the actual failure point.

## Rollback procedure

- Kubernetes: `kubectl rollout undo deployment/<service-name> -n <namespace>` (rolling
  deployments are the default — see `infra/k8s/`).
- Local/Compose: `docker compose up -d <service-name>` after checking out the previous image tag.

## Escalation

(Fill in: who owns this service, where to page, what's the acceptable time-to-acknowledge for a
production incident affecting it.)
