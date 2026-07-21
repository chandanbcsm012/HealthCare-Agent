"""Async SQLAlchemy engine/session wiring for doctor-service.

`build_engine`/`build_session_factory` are called once from the app factory (`main.py`) and
attached to `app.state`; `get_session` is the per-request FastAPI dependency routers use.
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
    return create_async_engine(database_url, pool_pre_ping=True)


def build_session_factory(engine: AsyncEngine) -> async_sessionmaker[AsyncSession]:
    return async_sessionmaker(engine, expire_on_commit=False)


async def get_session(request: Request) -> AsyncGenerator[AsyncSession, None]:
    """FastAPI dependency: `Depends(get_session)`. Reads the session factory the app factory
    attached to `app.state` so tests can point it at a Testcontainers Postgres without touching
    this module."""
    session_factory: async_sessionmaker[AsyncSession] = request.app.state.session_factory
    async with session_factory() as session:
        yield session
