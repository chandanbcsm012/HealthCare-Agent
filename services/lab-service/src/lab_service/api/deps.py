"""Stable dependency placeholders.

`get_db_session` and `get_current_user` are defined once here so both `Depends(...)` in routers
and `app.dependency_overrides[...]` refer to the same callable object. `main.create_app` wires the
real implementations (a real `AsyncSession` bound to the app's engine, real JWKS-backed JWT
verification); tests override them with a test-database session and a fake `TokenClaims`
respectively, per docs/architecture/05-api-conventions.md#authnauthz.
"""

from __future__ import annotations

from collections.abc import AsyncGenerator
from typing import Annotated

from fastapi import Depends
from shared_py.security import TokenClaims
from sqlalchemy.ext.asyncio import AsyncSession


async def get_db_session() -> AsyncGenerator[AsyncSession, None]:
    raise NotImplementedError(
        "get_db_session was not overridden — build the app via lab_service.main.create_app()"
    )
    yield  # pragma: no cover - unreachable, satisfies the AsyncGenerator return type


async def get_current_user() -> TokenClaims:
    raise NotImplementedError(
        "get_current_user was not overridden — build the app via lab_service.main.create_app()"
    )


DbSession = Annotated[AsyncSession, Depends(get_db_session)]
CurrentUser = Annotated[TokenClaims, Depends(get_current_user)]
