# recommendation-service

**Status**: Milestone 0 skeleton — a real, working FastAPI + Postgres scaffold with a
persistence-only API. Real ML/LLM-driven recommendation *generation* logic (deciding what to
recommend, by calling doctor-service/lab-service/appointment-service or an LLM) is deferred to
Milestone 4. See [../../milestones/roadmap.md](../../milestones/roadmap.md).

## Owns

Nearby hospital/doctor recommendations, alternative slot suggestions, health package
recommendations, and insurance suggestions.

## Layout

Follows the standard hexagonal layout in
[../../architecture/08-backend-architecture.md](../../architecture/08-backend-architecture.md):

```
services/recommendation-service/
├── src/recommendation_service/
│   ├── main.py                          # FastAPI app factory
│   ├── config.py                        # Settings(BaseAppSettings)
│   ├── api/v1/
│   │   ├── recommendations_router.py    # GET/POST /api/v1/recommendations
│   │   └── schemas.py                   # request/response Pydantic models
│   ├── domain/
│   │   ├── models.py                    # RecommendationEvent, RecommendationItem (plain Pydantic)
│   │   ├── repository.py                # RecommendationRepository Protocol
│   │   ├── services.py                  # create_recommendation_event / get_latest_recommendations
│   │   └── exceptions.py                # placeholder for domain-specific error codes
│   └── infra/
│       ├── db/
│       │   ├── models.py                # SQLAlchemy ORM models + async engine/session
│       │   ├── repository.py            # SqlAlchemyRecommendationRepository
│       │   └── session.py
│       ├── events/                      # placeholder: this service *consumes* events, none wired yet
│       └── clients/                     # placeholder: outbound HTTPX clients, none wired yet
├── alembic/                              # async migrations (env.py reads Settings.database_url)
├── tests/
│   ├── conftest.py                       # Testcontainers Postgres + httpx AsyncClient fixtures
│   └── api/                              # health + recommendations endpoint tests
├── Dockerfile
├── pyproject.toml
└── .env.example
```

## Database

`recommendation_db` (pgvector enabled for future semantic-similarity work — no `vector` column is
needed by either table yet) — see
[../../architecture/10-database-schema.md](../../architecture/10-database-schema.md#recommendation-service-recommendation_db-pgvector-enabled).

Two tables, one Alembic migration (`alembic/versions/0001_initial.py`):

- **`recommendation_events`** — `id` (uuid pk), `user_id` (uuid), `context_type`
  (`post_booking` | `search` | `proactive`), `created_at` (timestamptz, server default `now()`).
- **`recommendation_items`** — `id` (uuid pk), `recommendation_event_id` (uuid, FK →
  `recommendation_events.id`, `ON DELETE CASCADE`), `item_type`
  (`doctor` | `lab_package` | `insurance`), `item_ref` (uuid — the doctor/lab-package/insurance
  id in its owning service), `score` (float).

## API

All routes are unauthenticated in Milestone 0 (see the `TODO` in
`api/v1/recommendations_router.py`) — JWT verification via
`shared_py.security.build_current_user_dependency` lands once this is called from an
authenticated frontend context (Milestone 1+), per
[../../architecture/06-security-model.md](../../architecture/06-security-model.md).

### `GET /api/v1/recommendations?user_id=<uuid>`

Returns the `RecommendationItem`s belonging to the most recent `RecommendationEvent` for
`user_id`, as a standard `Page` (docs/architecture/05-api-conventions.md). If the user has no
recommendation event yet, returns an empty page (`items: []`, `total: 0`) rather than a 404 —
not having recommendations yet is an expected, non-error state.

### `POST /api/v1/recommendations`

Seeding/testing endpoint: persists a `RecommendationEvent` plus one or more
`RecommendationItem`s exactly as given in the request body. **Does not generate
recommendations** — there is no doctor-service/lab-service/appointment-service/LLM call here yet.
That real generation logic (e.g. "given this just-completed appointment, suggest a lab package
and an insurance plan") is explicitly out of scope for Milestone 0 and lands in Milestone 4.

Example request body:

```json
{
  "user_id": "8f14e45f-ceea-467e-9e14-9c1b9d0a1c1a",
  "context_type": "post_booking",
  "items": [
    { "item_type": "doctor", "item_ref": "...", "score": 0.91 },
    { "item_type": "lab_package", "item_ref": "...", "score": 0.62 }
  ]
}
```

## Depends on

`doctor-service`, `lab-service`, `appointment-service` (catalog/booking data via REST — no HTTPX
clients wired up yet; see `infra/clients/__init__.py`). Consumes
`healthcare.appointment.*`, `healthcare.doctor.availability-changed.v1`,
`healthcare.lab.availability-changed.v1` (no consumer wired up yet; see
`infra/events/__init__.py`) — a pure event/catalog consumer, so it can be built any time after the
event catalog is frozen without needing the producing services feature-complete.

## Run standalone

```bash
make dev SERVICE=recommendation-service
make test SERVICE=recommendation-service
```

## Testing

- `tests/conftest.py` spins up a throwaway Postgres+pgvector container per test
  (`shared_py.testing.postgres_container`), creates the schema from `Base.metadata` (equivalent
  to `alembic upgrade head` for Milestone 0's single migration), and exposes an `httpx.AsyncClient`
  built via `shared_py.testing.build_async_client`.
- `tests/api/test_health.py` — `/healthz` and `/readyz` (real `SELECT 1` DB check).
- `tests/api/test_recommendations.py` — `POST` persists an event + items; `GET` returns those
  items for the same `user_id`; `GET` for a user with no data returns an empty page.

## Troubleshooting / Runbook

Follow [../../runbooks/TEMPLATE.md](../../runbooks/TEMPLATE.md).
