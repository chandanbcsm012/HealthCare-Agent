"""Shared test fixtures.

`db_engine` spins up a throwaway Postgres via `shared_py.testing.postgres_container` and creates
the schema straight from `Base.metadata` (Alembic's own migration chain is exercised separately —
see docs/architecture/08-backend-architecture.md#testing-pyramid — this keeps API/integration
tests fast and independent of migration history). `app` builds the real FastAPI app via
`create_app()` and then overrides the DB session + auth dependencies exactly the way
`app.dependency_overrides` is designed to be used (see `lab_service.api.deps`), rather than
minting a real JWT.
"""

from __future__ import annotations

from collections.abc import AsyncGenerator
from uuid import uuid4

import pytest_asyncio
from fastapi import FastAPI
from httpx import AsyncClient
from lab_service.api.deps import get_current_user, get_db_session
from lab_service.config import Settings
from lab_service.infra.db.models import Base
from lab_service.infra.db.session import build_engine, build_session_factory, make_get_db_session
from lab_service.main import create_app
from shared_py.security import TokenClaims
from shared_py.testing import build_async_client, postgres_container  # noqa: F401 - fixture
from sqlalchemy.ext.asyncio import AsyncEngine

FAKE_USER = TokenClaims(sub=str(uuid4()), roles=["admin"], family_id=None, exp=9_999_999_999, iat=0)


@pytest_asyncio.fixture
async def db_engine(postgres_container: str) -> AsyncGenerator[AsyncEngine, None]:  # noqa: F811
    engine = build_engine(postgres_container)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    try:
        yield engine
    finally:
        await engine.dispose()


@pytest_asyncio.fixture
async def app(db_engine: AsyncEngine, postgres_container: str) -> FastAPI:  # noqa: F811
    settings = Settings(
        service_name="lab-service",
        database_url=postgres_container,
        otel_traces_enabled=False,
        prometheus_metrics_enabled=False,
        log_json=False,
    )
    application = create_app(settings)

    # Override the *test* engine's own session factory (independent from the one create_app()
    # built internally from settings.database_url) and the auth dependency with a fake user.
    session_factory = build_session_factory(db_engine)
    application.dependency_overrides[get_db_session] = make_get_db_session(session_factory)
    application.dependency_overrides[get_current_user] = lambda: FAKE_USER

    return application


@pytest_asyncio.fixture
async def client(app: FastAPI) -> AsyncGenerator[AsyncClient, None]:
    async with await build_async_client(app) as async_client:
        yield async_client
