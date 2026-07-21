"""Shared fixtures for appointment-service tests.

`postgres_container` (real Testcontainers Postgres) and `build_async_client` come straight from
`shared_py.testing` per docs/architecture/08-backend-architecture.md ("Testing pyramid"). The
`app` fixture builds the real FastAPI app via `main.create_app()`, points it at the Testcontainers
Postgres instance (running the Alembic-equivalent schema via `Base.metadata.create_all` — no need
to shell out to `alembic upgrade head` in-process), and overrides the JWT-verification dependency
with a fake `TokenClaims` so tests never need to mint a real JWT or reach a real auth-service.
"""

from __future__ import annotations

from collections.abc import AsyncGenerator
from datetime import UTC, datetime
from uuid import uuid4

import pytest_asyncio
from appointment_service.api.v1.dependencies import get_current_user
from appointment_service.infra.db.models import Base
from appointment_service.infra.db.session import build_session_factory
from appointment_service.main import create_app
from fastapi import FastAPI
from httpx import AsyncClient
from shared_py.security import TokenClaims

# Re-exported so pytest discovers them as fixtures in this conftest's namespace.
from shared_py.testing import build_async_client, postgres_container  # noqa: F401
from sqlalchemy.ext.asyncio import AsyncEngine, create_async_engine


def _fake_current_user() -> TokenClaims:
    now = int(datetime.now(UTC).timestamp())
    return TokenClaims(sub=str(uuid4()), roles=["patient"], family_id=None, exp=now + 3600, iat=now)


@pytest_asyncio.fixture
async def app(postgres_container: str) -> AsyncGenerator[FastAPI, None]:  # noqa: F811
    application = create_app()

    # Point the app at the throwaway Testcontainers database instead of whatever
    # `DATABASE_URL`/`.env` resolved to, and create the (Milestone 0) schema directly rather than
    # shelling out to `alembic upgrade head` for speed/isolation in tests.
    test_engine: AsyncEngine = create_async_engine(postgres_container, pool_pre_ping=True)
    async with test_engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)

    application.state.engine = test_engine
    application.state.session_factory = build_session_factory(test_engine)
    application.dependency_overrides[get_current_user] = _fake_current_user

    yield application

    await test_engine.dispose()


@pytest_asyncio.fixture
async def client(app: FastAPI) -> AsyncGenerator[AsyncClient, None]:
    async with await build_async_client(app) as http_client:
        yield http_client
