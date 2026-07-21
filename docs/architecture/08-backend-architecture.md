# Backend Architecture (per service)

Every FastAPI service follows the same internal (hexagonal) layout so any engineer/agent can
navigate any service the same way, without services sharing code.

## Directory shape (`services/<name>/`)

```
services/<name>/
├── src/<name>/
│   ├── main.py                  # FastAPI app factory: wires shared_py (logging, observability,
│   │                             #   error handlers, health router), mounts routers, middleware
│   ├── api/v1/                  # driving adapters: routers, request/response Pydantic schemas
│   │   └── <resource>_router.py
│   ├── domain/                  # framework-free business logic
│   │   ├── models.py             # domain entities/value objects (plain Python/Pydantic, not ORM)
│   │   ├── services.py           # use-case orchestration (the "application layer")
│   │   └── exceptions.py         # domain-specific AppError subclasses
│   ├── infra/                   # driven adapters
│   │   ├── db/
│   │   │   ├── models.py         # SQLAlchemy ORM models (separate from domain models)
│   │   │   └── repository.py     # implements a domain-defined repository Protocol
│   │   ├── events/               # EventProducer/Consumer wiring, topic constants, payload schemas
│   │   └── clients/               # HTTPX clients for calling other services (e.g. doctor client
│   │                              #   inside appointment-service)
│   └── config.py                 # Settings(BaseAppSettings) subclass with service-specific fields
├── alembic/
│   ├── env.py
│   └── versions/
├── tests/
│   ├── unit/                     # domain logic tests, no DB/broker
│   ├── integration/               # against a real Testcontainers Postgres (shared_py.testing)
│   └── api/                       # FastAPI TestClient / httpx AsyncClient against the app
├── Dockerfile
├── pyproject.toml
├── .env.example
└── README.md
```

## Why domain models ≠ ORM models

`domain/models.py` holds plain, framework-agnostic types business logic operates on;
`infra/db/models.py` holds SQLAlchemy `Base` subclasses mapped to tables. A thin mapping function
in `infra/db/repository.py` converts between them. This keeps domain logic testable without a
database and means a schema change (adding a column) doesn't necessarily ripple into every
function that touches the domain type. Services with genuinely simple CRUD (early milestones) may
collapse this distinction pragmatically — the layout is a ceiling to grow into, not a floor every
endpoint must hit on day one.

## Dependency direction

`api` depends on `domain`; `domain` depends on nothing service-specific (only `shared_py`
Protocols/types where genuinely cross-cutting); `infra` depends on `domain` (implements its
Protocols) but `domain` never imports from `infra`. This is what makes `domain/` unit-testable
without spinning up Postgres/Kafka.

## Async everywhere

All routes, DB access (`sqlalchemy[asyncio]` + `asyncpg`), and HTTP calls to other services
(`httpx.AsyncClient`) are async — no sync DB drivers, no blocking calls inside a route handler.

## Config

Each service defines `config.py`:

```python
from functools import lru_cache
from shared_py.config import BaseAppSettings

class Settings(BaseAppSettings):
    jwt_signing_key_path: str  # example: auth-service-only field

@lru_cache
def get_settings() -> Settings:
    return Settings(service_name="auth-service")
```

## Testing pyramid

Unit (domain logic, fast, no I/O) → integration (real Postgres via
`shared_py.testing.postgres_container`, real repository implementation) → API (FastAPI TestClient
exercising routers + error envelope + auth dependency) → contract (OpenAPI schema snapshot tests,
so an accidental breaking change is caught before it reaches a consumer) → the service's own
LangGraph workflow tests where applicable (ai-conversation-service only) → load/chaos scenarios
(Milestone 5, via Locust/k6 + a chaos-testing tool, documented per-service once implemented).
