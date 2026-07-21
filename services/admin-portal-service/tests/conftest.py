"""Shared fixtures for admin-portal-service tests.

Spins up a real, throwaway Postgres via `shared_py.testing.postgres_container`, creates the
schema straight from the ORM metadata (Milestone 0 has a single migration, so this stays in sync
with `alembic/versions/0001_initial.py`), and overrides two dependencies on the app under test:

* `infra.db.session.get_session` -> a session bound to the test database instead of
  `Settings.database_url`.
* `api.v1.onboarding_router.get_current_user` -> a fake `TokenClaims` (Milestone 0 has no real
  JWT issuance/JWKS yet, see `shared_py.security`). Individual tests can re-override this with a
  different role list via the `fake_current_user_factory` fixture to exercise `require_roles`
  (403 when the caller lacks `platform_admin`/`hospital_admin`).
"""

from __future__ import annotations

import os
from collections.abc import AsyncGenerator, Callable
from typing import TYPE_CHECKING, Any

import pytest
import pytest_asyncio
from httpx import AsyncClient
from shared_py.security import TokenClaims
from shared_py.testing import build_async_client, postgres_container  # noqa: F401 - fixture

if TYPE_CHECKING:
    from fastapi import FastAPI


def _fake_current_user_dependency(roles: list[str]) -> Callable[[], Any]:
    async def _fake_current_user() -> TokenClaims:
        return TokenClaims(sub="test-user", roles=roles, exp=9_999_999_999, iat=0)

    return _fake_current_user


@pytest.fixture
def fake_current_user_factory() -> Callable[[list[str]], Callable[[], Any]]:
    """Lets a test do `app.dependency_overrides[get_current_user] =
    fake_current_user_factory(["patient"])` to simulate a caller without the required role."""
    return _fake_current_user_dependency


@pytest_asyncio.fixture
async def app(postgres_container: str) -> AsyncGenerator[FastAPI, None]:  # noqa: F811
    # Point this process's Settings at the throwaway container *before* anything imports
    # admin_portal_service.config / admin_portal_service.infra.db.session, then clear their
    # lru_caches in case an earlier test (or the `admin_portal_service.main` module import
    # itself) already cached a different engine/settings instance. Without this, main.py's
    # `database_check` (a bare `get_engine()` call, not a FastAPI-overridable dependency) would
    # keep hitting whatever database_url was cached first — see the analogous auth-service fixture.
    os.environ["DATABASE_URL"] = postgres_container

    from admin_portal_service.api.v1.onboarding_router import get_current_user
    from admin_portal_service.config import get_settings
    from admin_portal_service.infra.db.models import Base
    from admin_portal_service.infra.db.session import get_engine

    get_settings.cache_clear()
    get_engine.cache_clear()

    from admin_portal_service.main import create_app

    fastapi_app = create_app()

    engine = get_engine()
    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)

    # Default: an authorized platform_admin caller. Tests exercising the 403 path override this
    # again with a different role list.
    fastapi_app.dependency_overrides[get_current_user] = _fake_current_user_dependency(
        ["platform_admin"]
    )

    yield fastapi_app

    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.drop_all)
    await engine.dispose()
    get_settings.cache_clear()
    get_engine.cache_clear()


@pytest.fixture
async def client(app: FastAPI) -> AsyncGenerator[AsyncClient, None]:
    async with await build_async_client(app) as async_client:
        yield async_client
