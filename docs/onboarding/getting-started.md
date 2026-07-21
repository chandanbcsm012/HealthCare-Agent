# Getting Started

## Prerequisites

`uv` ≥ 0.11, `pnpm` ≥ 9, Docker ≥ 24 with Compose v2, optionally `kubectl`/`kustomize`. See the
root [README.md](../../README.md) for the full quick-start.

## First-time setup

```bash
make sync                  # installs Python deps for every service in the uv workspace
pnpm install                 # installs frontend + shared-ts deps
make up                      # starts Postgres+pgvector, Redis, Redpanda, Ollama, Traefik, services, frontend
make setup-ollama             # pulls the default local LLM + embedding models (one-time)
```

Then apply migrations for whichever services you're working with:
`make migrate SERVICE=<name>`.

## Where to read next

1. [docs/architecture/00-overview.md](../architecture/00-overview.md) — what the system is and
   why it's shaped this way.
2. [docs/architecture/01-bounded-contexts.md](../architecture/01-bounded-contexts.md) — what each
   service owns and depends on.
3. [docs/milestones/roadmap.md](../milestones/roadmap.md) — what's built vs. planned.
4. If you're about to build a service: [docs/milestones/parallel-agent-plan.md](../milestones/parallel-agent-plan.md)
   for the path-ownership rules, and [docs/architecture/08-backend-architecture.md](../architecture/08-backend-architecture.md)
   for the internal layout every service follows.
5. [CONTRIBUTING.md](../../CONTRIBUTING.md) for the `shared/` boundary and PR expectations.

## Inner loop

```bash
make dev SERVICE=doctor-service   # infra deps + one service + frontend
make test SERVICE=doctor-service
make logs SERVICE=doctor-service
make lint
```

## Common issues

See [docs/runbooks/TEMPLATE.md](../runbooks/TEMPLATE.md) for the general
troubleshooting/incident-response shape every service's own runbook follows. Common local-dev
issues:

- **A service can't reach Postgres**: confirm `make up` finished healthchecks
  (`docker compose -f infra/docker-compose/docker-compose.yml ps` — every dependency should show
  `healthy`, not just `running`).
- **Ollama model not found**: run `make setup-ollama` once after the Ollama container is up.
- **`uv sync` resolution errors after pulling new agent work**: run `uv lock` at the repo root to
  refresh the lockfile against any new/changed service `pyproject.toml`, then `make sync` again.
