"""Async engine/session factory helpers.

Deliberately *not* a module-level singleton engine: the app factory (`lab_service.main.create_app`)
builds an engine from whatever `Settings` it's given, and tests do the same against a Testcontainers
Postgres URL. `make_get_db_session` produces the actual FastAPI dependency, which is wired in via
`app.dependency_overrides[get_db_session] = ...` — see `lab_service.api.deps`.
"""

from __future__ import annotations

from collections.abc import AsyncGenerator, Callable

from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)


def build_engine(database_url: str) -> AsyncEngine:
    return create_async_engine(database_url, pool_pre_ping=True)


def build_session_factory(engine: AsyncEngine) -> async_sessionmaker[AsyncSession]:
    return async_sessionmaker(engine, expire_on_commit=False)


def make_get_db_session(
    session_factory: async_sessionmaker[AsyncSession],
) -> Callable[[], AsyncGenerator[AsyncSession, None]]:
    async def get_db_session() -> AsyncGenerator[AsyncSession, None]:
        async with session_factory() as session:
            yield session

    return get_db_session
