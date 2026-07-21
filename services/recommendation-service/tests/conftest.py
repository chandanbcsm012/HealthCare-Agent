"""Shared fixtures for recommendation-service's test suite.

`app`/`client` spin up a real Testcontainers Postgres (`shared_py.testing.postgres_container`),
point `Settings.database_url` at it, create the schema directly from the ORM metadata (Milestone
0 has a single migration so this is equivalent to `alembic upgrade head` without shelling out to
the alembic CLI from within the test process), and build an `httpx.AsyncClient` against the app
via `shared_py.testing.build_async_client`.
"""

from __future__ import annotations

import os
from collections.abc import AsyncGenerator
from typing import TYPE_CHECKING

import pytest_asyncio
from httpx import AsyncClient

# Re-exporting this fixture (rather than just importing the module) is what makes pytest see it
# as a fixture named `postgres_container` usable by name in this file and in every test module
# under tests/.
from shared_py.testing import build_async_client, postgres_container  # noqa: F401

if TYPE_CHECKING:
    from fastapi import FastAPI


@pytest_asyncio.fixture
async def app(postgres_container: str) -> AsyncGenerator[FastAPI, None]:  # noqa: F811
    # Point this process's Settings at the throwaway container *before* anything imports
    # recommendation_service.config / recommendation_service.infra.db.session, then clear their
    # lru_caches in case an earlier test (or the `recommendation_service.main` module import
    # itself) already cached a different engine/settings instance.
    os.environ["DATABASE_URL"] = postgres_container

    from recommendation_service.config import get_settings
    from recommendation_service.infra.db.models import Base
    from recommendation_service.infra.db.session import get_engine

    get_settings.cache_clear()
    get_engine.cache_clear()

    from recommendation_service.main import create_app

    fastapi_app = create_app()

    engine = get_engine()
    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)

    yield fastapi_app

    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.drop_all)
    await engine.dispose()
    get_settings.cache_clear()
    get_engine.cache_clear()


@pytest_asyncio.fixture
async def client(app: FastAPI) -> AsyncGenerator[AsyncClient, None]:
    async with await build_async_client(app) as async_client:
        yield async_client
