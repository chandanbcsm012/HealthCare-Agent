"""JWT *verification* dependencies for downstream services.

Token issuance, refresh, password hashing, and the `User`/`Session` models are owned entirely by
Auth Service (services/auth-service). This module only lets other services verify a bearer token
against Auth Service's published JWKS and extract generic claims + do RBAC role checks.
"""

from __future__ import annotations

import time
from collections.abc import Awaitable, Callable
from typing import Annotated, Any

import httpx
import jwt
import structlog
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel

logger = structlog.get_logger()

_bearer_scheme = HTTPBearer(auto_error=False)


class TokenClaims(BaseModel):
    sub: str
    roles: list[str] = []
    family_id: str | None = None
    exp: int
    iat: int
    raw: dict[str, Any] = {}


class JWKSClient:
    """Fetches and TTL-caches Auth Service's JWKS document so we don't hit the network on every
    request."""

    def __init__(self, jwks_url: str, *, cache_ttl_seconds: float = 300.0) -> None:
        self._jwks_url = jwks_url
        self._cache_ttl_seconds = cache_ttl_seconds
        self._cached_at: float = 0.0
        self._cached_client: jwt.PyJWKClient | None = None

    def get_signing_key(self, token: str) -> jwt.PyJWK:
        now = time.monotonic()
        if self._cached_client is None or (now - self._cached_at) > self._cache_ttl_seconds:
            self._cached_client = jwt.PyJWKClient(self._jwks_url)
            self._cached_at = now
        return self._cached_client.get_signing_key_from_jwt(token)


# Precise parameter typing isn't expressible here (FastAPI resolves the `Depends(...)`-annotated
# parameter at call time); callers only need the awaited return type.
CurrentUserDependency = Callable[..., Awaitable[TokenClaims]]


def build_current_user_dependency(
    jwks_url: str, *, algorithms: list[str] | None = None, audience: str | None = None
) -> CurrentUserDependency:
    """Returns a FastAPI dependency: `CurrentUser = Depends(build_current_user_dependency(url))`."""
    jwks_client = JWKSClient(jwks_url)
    algorithms = algorithms or ["RS256"]

    async def get_current_user(
        credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(_bearer_scheme)],
    ) -> TokenClaims:
        if credentials is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED, detail="Missing bearer token"
            )
        token = credentials.credentials
        try:
            signing_key = jwks_client.get_signing_key(token)
            claims = jwt.decode(
                token,
                signing_key.key,
                algorithms=algorithms,
                audience=audience,
                options={"require": ["exp", "iat", "sub"]},
            )
        except jwt.PyJWTError as exc:
            logger.warning("jwt_verification_failed", error=str(exc))
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid or expired token"
            ) from exc
        except httpx.HTTPError as exc:
            logger.error("jwks_fetch_failed", error=str(exc))
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail="Could not verify token"
            ) from exc

        return TokenClaims(
            sub=claims["sub"],
            roles=claims.get("roles", []),
            family_id=claims.get("family_id"),
            exp=claims["exp"],
            iat=claims["iat"],
            raw=claims,
        )

    return get_current_user


def require_roles(
    get_current_user: CurrentUserDependency, *allowed_roles: str
) -> Callable[..., Awaitable[TokenClaims]]:
    """Usage: `Depends(require_roles(get_current_user, "admin", "doctor"))`, where
    `get_current_user` is whatever `build_current_user_dependency(...)` returned for this
    service."""

    async def _check(
        current_user: Annotated[TokenClaims, Depends(get_current_user)],
    ) -> TokenClaims:
        if not set(current_user.roles) & set(allowed_roles):
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Insufficient role")
        return current_user

    return _check
