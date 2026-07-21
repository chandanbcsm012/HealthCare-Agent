# admin-portal-service

**Status**: Milestone 0 skeleton — a real, running FastAPI service with one working resource
(`onboarding-requests`) backed by Postgres. Full onboarding review/approval workflows, pricing
management, and platform configuration land in Milestone 4. See
[../../milestones/roadmap.md](../../milestones/roadmap.md).

## Owns

Hospital/doctor/lab onboarding workflows, pricing management, and platform configuration. This is
the backend for the admin UI described in
[../../architecture/12-ux-flows.md](../../architecture/12-ux-flows.md#7-admin-portal-onboarding).

## What exists today (Milestone 0)

- **`OnboardingRequest`** — the only entity implemented so far: `id` (UUID PK), `entity_type`
  (`hospital`/`doctor`/`lab`), `status` (defaults to `SUBMITTED`; no state machine yet — approval
  transitions are Milestone 4), `submitted_data` (JSONB, arbitrary onboarding form payload),
  `created_at`. See `src/admin_portal_service/domain/models.py` and
  `src/admin_portal_service/infra/db/models.py`.
- **`POST /api/v1/onboarding-requests`** — create a submission. Requires a verified bearer JWT
  (`shared_py.security.build_current_user_dependency`) plus the `platform_admin` or
  `hospital_admin` role (`shared_py.security.require_roles`).
- **`GET /api/v1/onboarding-requests/{id}`** — fetch by id (same auth requirement); 404 via
  `shared_py.errors.NotFoundError` if unknown.
- **`/healthz`**, **`/readyz`** (real `SELECT 1` DB check), **`/metrics`** — via
  `shared_py.health` / `shared_py.observability`.
- Structured logging, correlation IDs, the standard `{"error": {...}}` envelope, and CORS — all
  wired in `src/admin_portal_service/main.py` per
  [../../architecture/08-backend-architecture.md](../../architecture/08-backend-architecture.md).

**Not yet implemented** (Milestone 4, unless noted): the review/approve/reject state machine for
`OnboardingRequest.status`; the `onboarding_documents` and `platform_config` tables from the ERD
below; calls to doctor-service/lab-service to actually provision the entity once approved
(`infra/clients/`); any events published on approval (`infra/events/`); pagination/list endpoints
for onboarding requests (`shared_py.pagination.Page`); real JWT issuance and role claims (owned by
auth-service, Milestone 1) — until then, `get_current_user` is a placeholder JWKS-verification
dependency and tests override it directly with fake `TokenClaims`.

## Database

`admin_db` — see
[../../architecture/10-database-schema.md](../../architecture/10-database-schema.md#admin-portal-service-admin_db)
for the full target ERD (`ONBOARDING_REQUESTS`, `ONBOARDING_DOCUMENTS`, `PLATFORM_CONFIG`).
Milestone 0's Alembic chain (`alembic/versions/0001_initial.py`) only creates
`onboarding_requests`; the other two tables are added when their corresponding features land.

## Depends on

`auth-service` (JWT verification via JWKS, `platform_admin`/`hospital_admin` role checks — real
issuance/roles land Milestone 1), `doctor-service` and `lab-service` (to actually create/update
onboarded entities — Milestone 4, not called yet).

## Project layout

```
services/admin-portal-service/
├── src/admin_portal_service/
│   ├── main.py                    # FastAPI app factory
│   ├── config.py                  # Settings(BaseAppSettings)
│   ├── api/v1/
│   │   ├── onboarding_router.py   # POST/GET /api/v1/onboarding-requests
│   │   └── schemas.py             # request/response Pydantic models
│   ├── domain/
│   │   ├── models.py              # OnboardingRequest (framework-free)
│   │   ├── repository.py          # OnboardingRequestRepository Protocol
│   │   ├── services.py            # create/get use cases
│   │   └── exceptions.py          # placeholder for domain-specific error codes
│   └── infra/
│       ├── db/
│       │   ├── models.py          # OnboardingRequestModel (SQLAlchemy)
│       │   ├── repository.py      # SqlAlchemyOnboardingRequestRepository
│       │   └── session.py         # async engine/session factory
│       ├── events/                # placeholder, nothing published yet
│       └── clients/                # placeholder, no downstream calls yet
├── alembic/                        # async env.py + versions/0001_initial.py
├── tests/
│   ├── conftest.py                 # Testcontainers Postgres + fake-auth fixtures
│   ├── test_health.py
│   └── test_onboarding_router.py   # create, get, 404, and two 403 (role-check) tests
├── Dockerfile
├── pyproject.toml
└── .env.example
```

## Run standalone

```bash
make dev SERVICE=admin-portal-service
make test SERVICE=admin-portal-service
```

## Troubleshooting / Runbook

Follow [../../runbooks/TEMPLATE.md](../../runbooks/TEMPLATE.md).
