# doctor-service

**Status**: Milestone 0 skeleton — real, DB-backed `list`/`create` endpoints, a real Alembic
migration, and a real (pgvector-enabled) schema are in place. Full doctor search/matching
(semantic ranking via embeddings, availability-aware filtering) lands in Milestone 1. See
[../../milestones/roadmap.md](../../milestones/roadmap.md).

## Owns

Doctors, hospitals, clinics, schedules, availability slots, and doctor search (including
PGVector-backed semantic search — Milestone 1+).

## Database

`doctor_db` (pgvector enabled) — see
[../../architecture/10-database-schema.md](../../architecture/10-database-schema.md#doctor-service-doctor_db-pgvector-enabled).

Only the `doctors` table is implemented in Milestone 0 (migration
`alembic/versions/0001_initial.py`):

| column      | type            | notes                                                             |
| ----------- | --------------- | ------------------------------------------------------------------ |
| `id`        | uuid, PK        |                                                                    |
| `name`      | string          |                                                                    |
| `specialty` | string, indexed | filterable via `?specialty=`                                       |
| `gender`    | string          |                                                                    |
| `rating`    | float, default 0|                                                                    |
| `city`      | string, indexed | filterable via `?city=`                                            |
| `embedding` | `vector(768)`, nullable | column exists to prove pgvector extension/migration mechanics; no embedding is generated or queried yet — semantic search is Milestone 1 |

`hospitals`, `clinics`, `schedules`, and `availability_slots` from the ERD are **not** created yet
— they land with the corresponding Milestone 1 endpoints (doctor-clinic assignment, scheduling,
availability).

## Depends on

`auth-service` (JWT verification only, via `shared_py.security.build_current_user_dependency`).
Auth Service's real JWKS endpoint doesn't exist until Milestone 1, so today `POST` requests are
only ever exercised in tests via `app.dependency_overrides` — there is no way to obtain a real
bearer token yet.

## Run standalone

```bash
make dev SERVICE=doctor-service
make test SERVICE=doctor-service
```

## API summary

See `/docs` (Swagger) once the service is running, or
[../../architecture/05-api-conventions.md](../../architecture/05-api-conventions.md) for the
platform-wide conventions (pagination envelope, error envelope, correlation IDs) every route
below follows.

- `GET /api/v1/doctors` — paginated list (`page`, `size`, `sort`), optional `specialty` and `city`
  query filters. No authentication required.
- `POST /api/v1/doctors` — create a doctor. Requires `Authorization: Bearer <JWT>` (verified
  against Auth Service's JWKS per `shared_py.security`).
- `GET /healthz`, `GET /readyz` (checks Postgres connectivity via `SELECT 1`), `GET /metrics` —
  standard `shared_py` health/observability endpoints, excluded from OpenAPI docs.

## Internal layout

Follows the platform's standard hexagonal shape
([../../architecture/08-backend-architecture.md](../../architecture/08-backend-architecture.md)):

```
src/doctor_service/
├── main.py                       # app factory: shared_py logging/observability/errors/health, CORS
├── config.py                     # Settings(BaseAppSettings)
├── api/v1/
│   ├── doctors_router.py         # GET/POST /api/v1/doctors
│   └── schemas.py                # DoctorCreate, DoctorOut
├── domain/
│   ├── models.py                 # Doctor (plain dataclass, framework-free)
│   ├── repository.py             # DoctorRepository Protocol
│   └── services.py                # DoctorService (use-case orchestration)
└── infra/db/
    ├── models.py                  # DoctorModel (SQLAlchemy), pgvector Vector(768) column
    ├── session.py                 # async engine/session factory + get_session dependency
    └── repository.py              # SqlAlchemyDoctorRepository implementing the Protocol
```

`domain/exceptions.py` isn't present yet — Milestone 0's only failure modes (validation, missing
auth) are already handled generically by `shared_py.errors`/`shared_py.security`. It's added once
a real domain-specific error case exists (e.g. a uniqueness constraint in Milestone 1).

## Tests

```
tests/
├── conftest.py            # app/client fixtures: Testcontainers Postgres + fake auth override
├── unit/                  # DoctorService against an in-memory fake repository, no I/O
├── integration/           # SqlAlchemyDoctorRepository against a real Postgres+pgvector container
└── api/                   # httpx AsyncClient over ASGI: health checks + doctors router
```

Auth is exercised by overriding the `get_current_user` dependency (exported from
`api/v1/doctors_router.py`) with `app.dependency_overrides`, not by minting a real JWT — see
`tests/conftest.py`.

## Events published

`healthcare.doctor.availability-changed.v1` — see
[../../architecture/04-event-catalog.md](../../architecture/04-event-catalog.md). **Not yet
implemented**: no `infra/events/` module exists in Milestone 0 since there is no availability
data to change events about yet (`schedules`/`availability_slots` are Milestone 1).

## Troubleshooting / Runbook

Follow [../../runbooks/TEMPLATE.md](../../runbooks/TEMPLATE.md).
