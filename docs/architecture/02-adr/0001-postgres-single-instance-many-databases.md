# ADR 0001: One Postgres instance, one database per service (local dev only)

## Status
Accepted (local development scope only — see "Production" below).

## Context
Each of the 10 backend services owns its data exclusively (no shared DB access). We need a local
Docker Compose topology that respects this isolation without requiring 10 separate Postgres
containers, each carrying independent daemon/WAL/checkpoint/connection-pool overhead, on a
developer laptop.

## Decision
Run a single `pgvector/pgvector:pg16` container locally. An init script
(`infra/scripts/init-postgres.sh`) creates one database per service (`auth_db`, `doctor_db`, ...)
and enables the `vector` extension on the three that need it (doctor, ai_conversation,
recommendation). Each service connects only to its own database via its own `DATABASE_URL` and
runs its own independent Alembic migration chain against it.

## Consequences
- Real data isolation is preserved (no service can query another's tables — different databases,
  different connection strings, enforced at the SQL level).
- Local dev resource footprint stays low (~250MB for one Postgres process vs. 2.5GB+ for ten).
- Faster `docker compose up` and fewer flaky healthcheck races during parallel agent development.
- **Not** a production topology decision: production deployment should give each service its own
  managed instance (or at minimum, its own isolated logical replica/failover domain) since
  blast-radius isolation, independent scaling, and independent backup/restore schedules matter at
  10M-user scale. That production decision is deferred to a Milestone 5/6 ADR once real load and
  cost data exist.

## Alternatives considered
- **One container per service**: correct production analog, but 10x the local resource cost for
  zero additional dev-time isolation guarantee (SQL-level isolation from separate databases is
  already equivalent to separate containers from an application code's point of view).
- **Shared schema, prefixed tables**: rejected outright — this is exactly the coupling
  (`CONTRIBUTING.md`'s "no shared database access") the architecture forbids.
