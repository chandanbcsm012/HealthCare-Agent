"""Shared pytest fixtures for notification-service tests.

`db_url` points `Settings.database_url` at a throwaway Testcontainers Postgres
(`shared_py.testing.postgres_container`) for the duration of one test, clearing the `lru_cache`d
`get_settings`/`get_engine` so the change actually takes effect, and creates the schema directly
from `Base.metadata` (no Alembic run needed for tests). `app`/`client` build a real FastAPI app +
httpx AsyncClient against that database. `session` gives DB-level tests (e.g. the consumer unit
test) a raw `AsyncSession` on the same database.
"""

from __future__ import annotations

import os
from collections.abc import AsyncGenerator
from typing import TYPE_CHECKING

import pytest
from httpx import AsyncClient
from shared_py.testing import build_async_client, postgres_container  # noqa: F401 - fixture import

if TYPE_CHECKING:
    from fastapi import FastAPI
    from sqlalchemy.ext.asyncio import AsyncSession

__all__ = ["postgres_container"]


@pytest.fixture
async def db_url(postgres_container: str) -> AsyncGenerator[str, None]:
    from notification_service.config import get_settings
    from notification_service.infra.db.models import Base
    from notification_service.infra.db.session import get_engine

    previous = os.environ.get("DATABASE_URL")
    os.environ["DATABASE_URL"] = postgres_container
    get_settings.cache_clear()
    get_engine.cache_clear()

    engine = get_engine()
    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)

    try:
        yield postgres_container
    finally:
        await engine.dispose()
        get_settings.cache_clear()
        get_engine.cache_clear()
        if previous is None:
            os.environ.pop("DATABASE_URL", None)
        else:
            os.environ["DATABASE_URL"] = previous


@pytest.fixture
def app(db_url: str) -> FastAPI:
    from notification_service.main import create_app

    return create_app()


@pytest.fixture
async def client(app: FastAPI) -> AsyncGenerator[AsyncClient, None]:
    async with await build_async_client(app) as async_client:
        yield async_client


@pytest.fixture
async def session(db_url: str) -> AsyncGenerator[AsyncSession, None]:
    from notification_service.infra.db.session import get_sessionmaker

    sessionmaker = get_sessionmaker()
    async with sessionmaker() as db_session:
        yield db_session
