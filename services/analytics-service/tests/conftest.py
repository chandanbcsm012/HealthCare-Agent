"""Shared fixtures for analytics-service tests (see docs/architecture/08-backend-architecture.md
"Testing pyramid").

`postgres_container` and `build_async_client` are imported (not re-implemented) from
`shared_py.testing` — importing a `@pytest.fixture`-decorated function into a conftest makes it
discoverable by pytest for every test under this directory, same as defining it locally.

Each test that requests `app` (directly or transitively via `client`/`session`) gets its own
throwaway Postgres container: `app` points the module-level `get_settings`/`get_engine` caches in
`analytics_service.config` / `analytics_service.infra.db.session` at that container's URL, then
creates the schema with `Base.metadata.create_all` (rather than running Alembic migrations
in-process, to stay close to the ORM models under test) before building the FastAPI app.
"""

from __future__ import annotations

from collections.abc import AsyncGenerator

import pytest
from analytics_service.config import get_settings
from analytics_service.infra.db.models import Base
from analytics_service.infra.db.session import get_engine, get_sessionmaker
from fastapi import FastAPI
from httpx import AsyncClient
from shared_py.testing import build_async_client, postgres_container  # noqa: F401
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker


@pytest.fixture
async def app(
    postgres_container: str,  # noqa: F811
    monkeypatch: pytest.MonkeyPatch,
) -> AsyncGenerator[FastAPI, None]:
    monkeypatch.setenv("DATABASE_URL", postgres_container)
    get_settings.cache_clear()
    get_engine.cache_clear()

    engine = get_engine()
    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)

    from analytics_service.main import create_app

    application = create_app()
    yield application

    await engine.dispose()
    get_settings.cache_clear()
    get_engine.cache_clear()


@pytest.fixture
async def session(app: FastAPI) -> AsyncGenerator[AsyncSession, None]:
    """A direct DB session against the same test container `app` is wired to, for seeding rows
    or asserting on rows a handler wrote — bypassing the HTTP layer."""
    sessionmaker: async_sessionmaker[AsyncSession] = get_sessionmaker()
    async with sessionmaker() as db_session:
        yield db_session


@pytest.fixture
async def client(app: FastAPI) -> AsyncGenerator[AsyncClient, None]:
    async with await build_async_client(app) as http_client:
        yield http_client
