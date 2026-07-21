# lab-service

**Status**: Milestone 0 scaffold, implemented (not just stubbed) end to end: a real FastAPI app,
async SQLAlchemy + Alembic migration chain, one domain entity (`LabCenter`) with a working
list/create API behind JWT verification, and a test suite (unit + API). Diagnostic packages,
pricing, and real slot availability land in Milestone 1 — see
[../../milestones/roadmap.md](../../milestones/roadmap.md).

## Owns

Lab centers (implemented), diagnostic packages, pricing, home collection availability
(`LabCenter.home_collection_available` flag exists; the underlying booking/slot logic doesn't
yet), and lab slot availability (deferred).

## Layout

Follows [../../architecture/08-backend-architecture.md](../../architecture/08-backend-architecture.md):

```
services/lab-service/
├── src/lab_service/
│   ├── main.py                    # FastAPI app factory
│   ├── config.py                  # Settings(BaseAppSettings)
│   ├── api/
│   │   ├── deps.py                # get_db_session / get_current_user placeholders, overridden
│   │   │                          #   by main.create_app() (real) and tests (fake session/user)
│   │   └── v1/
│   │       ├── labs_router.py     # GET/POST /api/v1/labs
│   │       └── schemas.py         # LabCenterCreate / LabCenterResponse
│   ├── domain/
│   │   ├── models.py              # LabCenter (plain dataclass, framework-free)
│   │   ├── repository.py          # LabCenterRepository Protocol (domain-owned port)
│   │   ├── services.py            # LabCenterService (use-case orchestration)
│   │   └── exceptions.py          # DuplicateLabCenterError(ConflictError)
│   └── infra/db/
│       ├── models.py              # LabCenterORM (SQLAlchemy)
│       ├── session.py             # engine/session-factory builders
│       └── repository.py          # SqlAlchemyLabCenterRepository (implements the Protocol)
├── alembic/{env.py,versions/0001_initial.py}
├── tests/{unit,api}/
├── Dockerfile
├── pyproject.toml
└── .env.example
```

## Database

`lab_db` — see
[../../architecture/10-database-schema.md](../../architecture/10-database-schema.md#lab-service-lab_db).
Only `lab_centers` exists so far (migration `0001_initial`):

| column | type | notes |
|---|---|---|
| `id` | uuid, PK | |
| `name` | string(255) | |
| `city` | string(255) | indexed (`ix_lab_centers_city`), used by the `?city=` filter |
| `home_collection_available` | boolean | default `false` |
| `created_at` | timestamptz | server default `now()` |

`(name, city)` has a unique constraint (`uq_lab_centers_name_city`) — creating a duplicate pair
returns `409 CONFLICT` / `DUPLICATE_LAB_CENTER`. `lab_packages`, `package_pricing`, and
`lab_availability_slots` are not yet modeled; adding them is Milestone 1 work (new Alembic
revision(s), new domain entities/services, new routers).

## Depends on

`auth-service` (JWT verification only, via `shared_py.security.build_current_user_dependency`
against `AUTH_JWKS_URL`).

## Run standalone

```bash
make dev SERVICE=lab-service
make test SERVICE=lab-service
```

Migrations: `uv run --package lab-service alembic -c services/lab-service/alembic.ini upgrade head`
(reads `DATABASE_URL` from the environment/`.env`, same as the running service).

## API summary

`GET /api/v1/labs` — paginated (`page`, `size`, `sort=-created_at,name`), optional `?city=`
filter, no auth required. `POST /api/v1/labs` — creates a lab center, requires
`Authorization: Bearer <JWT>` verified against Auth Service's JWKS. Both follow the standard
envelope/pagination shape in
[../../architecture/05-api-conventions.md](../../architecture/05-api-conventions.md). Full
request/response schemas: `/docs` (Swagger) once the service is running, or `/openapi.json`.

Not yet implemented (Milestone 1): `GET /api/v1/labs/{id}`, update/delete, nested
package/pricing endpoints, availability-slot booking endpoints.

## Events published

`healthcare.lab.availability-changed.v1` — see
[../../architecture/04-event-catalog.md](../../architecture/04-event-catalog.md). **Not wired up
yet**: there is no availability/slot concept in Milestone 0, so nothing currently produces this
event. It will be published from the Milestone 1 availability-slot service once that lands
(`shared_py.events.EventProducer`, payload defined in this service, not `shared_py`).

## Auth

Every route except `/healthz`, `/readyz`, `/metrics`, and `GET /api/v1/labs` requires a bearer
JWT verified via `shared_py.security.build_current_user_dependency(settings.auth_jwks_url)`. No
RBAC role check is enforced yet on `POST /api/v1/labs` (any authenticated caller can create a lab
center) — adding a `require_roles(get_current_user, "admin")` check is Milestone 1 scope once the
admin-portal onboarding flow exists.

## Testing

- `tests/unit/` — `LabCenterService` against an in-memory fake repository, no I/O.
- `tests/api/` — FastAPI app built via `lab_service.main.create_app()`, DB session dependency
  overridden with a session bound to a Testcontainers Postgres (`shared_py.testing.postgres_container`),
  auth dependency overridden with a fake `TokenClaims` (see `tests/conftest.py`) rather than
  minting a real JWT. Covers health checks, list/create, city filtering, duplicate-conflict, and
  the unauthenticated-request path.

Written but **not executed** as part of this scaffold — run via `make test SERVICE=lab-service`
locally or CI (`.github/workflows/lab-service.yml`).

## Troubleshooting / Runbook

Follow [../../runbooks/TEMPLATE.md](../../runbooks/TEMPLATE.md).
