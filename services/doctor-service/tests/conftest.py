"""Shared fixtures for doctor-service tests.

`postgres_container` and `build_async_client` come from `shared_py.testing` (Testcontainers
Postgres + an httpx `AsyncClient` wired to the app over ASGI, no real network). The auth
dependency (`get_current_user`, built in `api/v1/doctors_router.py` from
`shared_py.security.build_current_user_dependency`) is overridden with a fake `TokenClaims`
rather than minting a real JWT, since Auth Service's JWKS doesn't exist until Milestone 1.
"""

from __future__ import annotations

from collections.abc import AsyncIterator

import pytest_asyncio
from doctor_service.api.v1.doctors_router import get_current_user
from doctor_service.config import Settings, get_settings
from doctor_service.infra.db.models import Base
from doctor_service.main import create_app
from fastapi import FastAPI
from httpx import AsyncClient
from shared_py.security import TokenClaims
from shared_py.testing import build_async_client, postgres_container  # noqa: F401 - fixture
from sqlalchemy import text

FAKE_USER = TokenClaims(
    sub="00000000-0000-0000-0000-000000000001",
    roles=["doctor_admin"],
    exp=9999999999,
    iat=0,
)


@pytest_asyncio.fixture
async def app(postgres_container: str) -> AsyncIterator[FastAPI]:  # noqa: F811
    """A fresh FastAPI app per test, pointed at a throwaway Testcontainers Postgres, with schema
    created directly from the SQLAlchemy metadata (exercising the same shape the Alembic
    migration encodes, without needing to run Alembic itself in tests)."""
    get_settings.cache_clear()
    settings = Settings(service_name="doctor-service", database_url=postgres_container)

    application = create_app(settings)

    async with application.state.engine.begin() as conn:
        # The Testcontainers image ships the pgvector extension's files but doesn't enable it in
        # a fresh database by default — docker-compose's init-postgres.sh does this for the
        # real local-dev DB, but this ad-hoc test database needs the same DDL run explicitly
        # before `embedding VECTOR(768)` is a valid column type.
        await conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
        await conn.run_sync(Base.metadata.create_all)

    application.dependency_overrides[get_current_user] = lambda: FAKE_USER

    yield application

    await application.state.engine.dispose()


@pytest_asyncio.fixture
async def client(app: FastAPI) -> AsyncIterator[AsyncClient]:
    async with await build_async_client(app) as async_client:
        yield async_client
