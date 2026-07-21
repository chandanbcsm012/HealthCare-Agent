# auth-service

**Status**: Milestone 0 skeleton — real DB-backed user registration/lookup and a placeholder
JWKS endpoint are implemented and tested; real JWT issuance, OAuth, and RBAC land in Milestone 1.
See [../../milestones/roadmap.md](../../milestones/roadmap.md).

## Owns

`User` records today. `FamilyMember`, `Session` (refresh tokens), and `Role` (see the ERD in
[../../architecture/10-database-schema.md](../../architecture/10-database-schema.md#auth-service-auth_db))
are modeled in the architecture docs but not yet implemented — they land in Milestone 1 alongside
real JWT issuance and family-member management. auth-service is also the sole owner of the
`/.well-known/jwks.json` endpoint every other service verifies tokens against.

## Package layout

Python package name under `src/`: **`auth_service`**. Follows the standard hexagonal layout in
[../../architecture/08-backend-architecture.md](../../architecture/08-backend-architecture.md):

```
src/auth_service/
├── main.py                  # FastAPI app factory
├── config.py                 # Settings(BaseAppSettings) — no extra fields yet
├── api/v1/
│   ├── users_router.py        # POST /api/v1/users, GET /api/v1/users/{id}
│   ├── jwks_router.py          # GET /.well-known/jwks.json (placeholder, see below)
│   └── schemas.py               # request/response Pydantic models
├── domain/
│   ├── models.py                # framework-free `User` entity
│   ├── repository.py             # `UserRepository` Protocol
│   ├── services.py                # register_user / get_user use cases
│   └── exceptions.py               # placeholder for domain-specific error codes (Milestone 1)
└── infra/
    ├── db/
    │   ├── models.py               # SQLAlchemy `UserModel` (maps to the `users` table)
    │   ├── session.py               # async engine/session factory from `Settings.database_url`
    │   └── repository.py             # `SqlAlchemyUserRepository`
    ├── events/                       # placeholder — no events published yet
    └── clients/                       # placeholder — auth-service calls no other service
```

## Database (`auth_db`)

One table so far: `users` (`id` uuid PK, `phone_number` unique, `email` unique nullable,
`family_id` nullable, `created_at` timestamptz). Migration: `alembic/versions/0001_initial.py`.
`alembic/env.py` builds its own async engine from `Settings.database_url` (same field every
service reads via `shared_py.config.BaseAppSettings`) and runs migrations via
`connection.run_sync(...)`.

```bash
cd services/auth-service
uv run alembic upgrade head
```

Full ERD (including tables not yet implemented) in
[../../architecture/10-database-schema.md](../../architecture/10-database-schema.md#auth-service-auth_db).

## API

Unauthenticated by design — auth-service is the JWT *issuer*, not a verifier of itself (see
[../../architecture/06-security-model.md](../../architecture/06-security-model.md)).

- `POST /api/v1/users` — register. Body: `phone_number` (required), `email` (optional),
  `family_id` (optional). Returns `201` with the created user, or `409 CONFLICT` if
  `phone_number` already exists.
- `GET /api/v1/users/{id}` — `200` with the user, or `404 NOT_FOUND`.
- `GET /.well-known/jwks.json` — returns `{"keys": []}`. A real endpoint (not a 404) so
  `shared_py.security.JWKSClient` has something to hit today. **Milestone 1 TODO**: generate a
  real RSA keypair, publish the public key(s) here in JWK format, and issue real signed
  access/refresh tokens.
- `/healthz`, `/readyz` (checks Postgres via `SELECT 1`), `/metrics` — via `shared_py.health` and
  `shared_py.observability`, per platform convention.

All error responses use the standard envelope from `shared_py.errors` — see
[../../architecture/05-api-conventions.md](../../architecture/05-api-conventions.md).

## Tests

```
tests/
├── conftest.py            # `app`/`client` fixtures: real Testcontainers Postgres
│                           #   (shared_py.testing.postgres_container), schema created from ORM
│                           #   metadata, httpx.AsyncClient via shared_py.testing.build_async_client
├── unit/                   # domain/services.py against an in-memory fake repository, no I/O
└── api/                    # FastAPI routes against the real Postgres container:
    ├── test_health.py        # /healthz, /readyz
    ├── test_jwks.py           # /.well-known/jwks.json placeholder shape
    ├── test_users_register.py # POST /api/v1/users incl. duplicate-phone 409
    └── test_users_get.py      # GET /api/v1/users/{id} incl. 404
```

Test dependencies are declared as a `[dependency-groups] test` group in `pyproject.toml`
(`pytest`, `pytest-asyncio`, `httpx`, `testcontainers[postgres]`) rather than as regular
dependencies, so a production install (`uv sync --no-dev` in the Dockerfile) doesn't pull them in.

```bash
make test SERVICE=auth-service
# or, from services/auth-service:
uv run pytest
```

## Depends on

Nothing (the only service with zero cross-service dependencies) — this is deliberate, since it
must be usable before any other service exists.

## Run standalone

```bash
make dev SERVICE=auth-service
make test SERVICE=auth-service
```

## Config

See `.env.example` for every environment variable this service reads (all inherited from
`shared_py.config.BaseAppSettings` — Milestone 0 adds no service-specific fields to `Settings`).

## Troubleshooting / Runbook

Follow [../../runbooks/TEMPLATE.md](../../runbooks/TEMPLATE.md); fill in service-specific detail
as the service matures past the Milestone 0 skeleton.
