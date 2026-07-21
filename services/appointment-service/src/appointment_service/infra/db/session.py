"""Async SQLAlchemy engine/session plumbing.

The engine and session factory are built once in `main.create_app()` and stashed on
`app.state` (rather than as module-level globals) so tests can swap in a Testcontainers Postgres
engine per-test without needing to reload this module — see `tests/conftest.py`.
"""

from __future__ import annotations

from collections.abc import AsyncGenerator

from fastapi import Request
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)


def build_engine(database_url: str) -> AsyncEngine:
    return create_async_engine(database_url, pool_pre_ping=True, future=True)


def build_session_factory(engine: AsyncEngine) -> async_sessionmaker[AsyncSession]:
    return async_sessionmaker(engine, expire_on_commit=False)


async def get_db_session(request: Request) -> AsyncGenerator[AsyncSession, None]:
    """FastAPI dependency: `Depends(get_db_session)`. Reads the session factory off
    `request.app.state.session_factory` (set in `main.create_app`) rather than a module-level
    singleton, so it targets whatever engine the current app instance was built with."""
    session_factory: async_sessionmaker[AsyncSession] = request.app.state.session_factory
    async with session_factory() as session:
        yield session
