"""Async SQLAlchemy engine + session factory, built from `Settings.database_url`.

One process-wide engine (`get_engine`), cached with `lru_cache` so `main.py`, the standalone
Kafka consumer (`analytics_service.consumer`), and Alembic's `env.py` share the same construction
logic without any of them importing another.
"""

from __future__ import annotations

from collections.abc import AsyncGenerator
from functools import lru_cache

from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from analytics_service.config import get_settings


@lru_cache
def get_engine() -> AsyncEngine:
    return create_async_engine(get_settings().database_url, pool_pre_ping=True)


def get_sessionmaker() -> async_sessionmaker[AsyncSession]:
    return async_sessionmaker(get_engine(), expire_on_commit=False)


async def get_session() -> AsyncGenerator[AsyncSession, None]:
    """FastAPI dependency: `session: Annotated[AsyncSession, Depends(get_session)]`."""
    sessionmaker = get_sessionmaker()
    async with sessionmaker() as session:
        yield session
