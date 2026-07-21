# Parallel Agent Development Plan

How work is actually assigned to independent Claude Code agents (or independent engineers/teams,
if executed by humans) across the milestones in [roadmap.md](roadmap.md). The goal: each agent
can work simultaneously without file-level or contract-level collisions.

## Agent-to-scope mapping

| Agent | Owns | Milestone(s) |
|---|---|---|
| Agent 1 — Platform | `shared/`, `infra/`, `docs/`, `.github/` templates | M0 (done), then cross-cutting in M5 |
| Agent 2 — Auth | `services/auth-service/`, `docs/services/auth-service/` | M1 |
| Agent 3 — Doctor | `services/doctor-service/`, `docs/services/doctor-service/` | M1 |
| Agent 4 — Lab | `services/lab-service/`, `docs/services/lab-service/` | M1 |
| Agent 5 — Appointment | `services/appointment-service/`, `docs/services/appointment-service/` | M2 |
| Agent 6 — AI Conversation | `services/ai-conversation-service/`, `docs/services/ai-conversation-service/` | M3 |
| Agent 7 — Notification | `services/notification-service/`, `docs/services/notification-service/` | M2 |
| Agent 8 — Payment | `services/payment-service/`, `docs/services/payment-service/` | M2 |
| Agent 9 — Recommendation | `services/recommendation-service/`, `docs/services/recommendation-service/` | M4 |
| Agent 10 — Admin Portal | `services/admin-portal-service/`, `docs/services/admin-portal-service/` | M4 |
| Agent 11 — Analytics | `services/analytics-service/`, `docs/services/analytics-service/` | M4 |
| Agent 12 — Frontend | `frontend/`, `docs/services/frontend/` | M0 skeleton, feature-complete in M4 |

## Hard path-ownership rule

Every agent's brief includes this contract verbatim:

> You may create/modify files only under `services/<your-service>/` and
> `docs/services/<your-service>/` (or `frontend/` and `docs/services/frontend/` for the frontend
> agent). You may **read** `shared/shared-py`, `shared/shared-ts`, `docs/architecture/`, and other
> services' OpenAPI specs, but never modify them. If you believe `shared/` needs a change, stop
> and report it instead of editing it — do not implement the change yourself.

This is what lets N agents run in the same milestone concurrently without merge conflicts: their
write-paths never overlap.

## The `shared/` change process

Because `shared/shared-py` and `shared/shared-ts` are consumed by every service, changes to them
are **never** made inside a per-service agent's fan-out. Instead:

1. Before a milestone's agents are launched, one dedicated step (a single agent or a manual PR)
   makes any `shared/` additions that milestone's services will need — e.g., before Milestone 2
   fans out, if Appointment/Payment/Notification need a new `shared_py.idempotency` helper, that
   lands first, alone, on its own branch.
2. That change is reviewed and merged to the integration branch **before** the milestone's
   parallel agents are created from that commit.
3. Only after that does fan-out happen — so no two agents ever race to modify the same shared
   file, and every agent in the milestone starts from a commit where the shared contract they
   need already exists.

## Contract-first discipline

Any service producing a REST API or Kafka event consumed by a later-milestone service must have
its OpenAPI spec / event schema committed **before** the dependent agents are launched (either in
the producing agent's own PR, or in the dedicated shared-update step above), so downstream agents
can code against a real contract instead of guessing. The event catalog
([../architecture/04-event-catalog.md](../architecture/04-event-catalog.md)) is the running
source of truth for this — every new event gets a row in the same PR that introduces it.

## Isolation mechanics

Once this repository is a git repo with an integration branch (true from the end of Milestone 0
onward), each per-service agent works in its own git worktree on its own branch
(`feat/<service-name>`), all forked from the same integration-branch commit for that milestone.
This gives true filesystem isolation in addition to the path-ownership rule above. Each agent:

- Runs only its own service's lint/tests before finishing (`make test SERVICE=<name>`, `make lint`
  scoped to its own paths) — never the whole monorepo's suite.
- Opens a PR from its worktree branch to the integration branch when done.
- Is validated independently by CI (`.github/workflows/<service>.yml`, path-filtered to its own
  directory plus `shared/**`), so merge order across services rarely conflicts at the file level.

## Per-agent deliverables checklist (every service, every milestone)

- `pyproject.toml`, `src/` (hexagonal layout per
  [../architecture/08-backend-architecture.md](../architecture/08-backend-architecture.md)),
  real SQLAlchemy models + Alembic migration for its core entities, real API routers backed by
  the database (not stubs), `tests/` (unit + integration + API), `Dockerfile`, `.env.example`.
- `docs/services/<name>/README.md` covering: what the service owns, how to run it standalone
  (`make dev SERVICE=<name>`), its own API surface summary, its own database schema (link to
  [../architecture/10-database-schema.md](../architecture/10-database-schema.md) plus anything
  that's diverged), a troubleshooting section, and a runbook following
  [../runbooks/TEMPLATE.md](../runbooks/TEMPLATE.md).
- Any new Kafka topic added to [../architecture/04-event-catalog.md](../architecture/04-event-catalog.md)
  in the same PR.
- Its own CI caller workflow (already scaffolded in Milestone 0 — the agent should not need to
  hand-write a new one, only keep it passing).
