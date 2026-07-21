"""Shared fixtures for payment-service tests.

`postgres_container` is imported (not redefined) from `shared_py.testing` — importing a
`@pytest.fixture`-decorated function into a conftest module makes it discoverable the same as one
defined locally. Each test gets a throwaway Postgres container with the ORM schema created via
`Base.metadata.create_all` (simpler than invoking Alembic for test setup; Alembic is still the
source of truth for real deployments — see `alembic/versions/0001_initial.py`).

Auth is stubbed via `app.dependency_overrides` on `get_current_user`, per
docs/architecture/05-api-conventions.md ("AuthN/AuthZ") — tests never mint real JWTs.
"""

from __future__ import annotations

from collections.abc import AsyncGenerator

import pytest_asyncio
from fastapi import FastAPI
from httpx import AsyncClient
from payment_service.api.v1.payments_router import get_current_user
from payment_service.infra.db.models import Base
from payment_service.infra.db.session import get_session
from payment_service.main import create_app
from shared_py.security import TokenClaims
from shared_py.testing import build_async_client, postgres_container  # noqa: F401
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)


@pytest_asyncio.fixture
async def db_engine(postgres_container: str) -> AsyncGenerator[AsyncEngine, None]:  # noqa: F811
    engine = create_async_engine(postgres_container)
    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)
    yield engine
    await engine.dispose()


@pytest_asyncio.fixture
async def app(db_engine: AsyncEngine) -> FastAPI:
    application = create_app()
    sessionmaker = async_sessionmaker(db_engine, expire_on_commit=False)

    async def override_get_session() -> AsyncGenerator[AsyncSession, None]:
        async with sessionmaker() as session:
            yield session

    async def override_get_current_user() -> TokenClaims:
        return TokenClaims(sub="test-patient", roles=["patient"], exp=9999999999, iat=0)

    application.dependency_overrides[get_session] = override_get_session
    application.dependency_overrides[get_current_user] = override_get_current_user
    return application


@pytest_asyncio.fixture
async def client(app: FastAPI) -> AsyncGenerator[AsyncClient, None]:
    async with await build_async_client(app) as async_client:
        yield async_client
