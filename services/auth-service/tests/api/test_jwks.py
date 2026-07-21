"""The JWKS endpoint is a Milestone 0 placeholder — see auth_service.api.v1.jwks_router — but must
be a real 200 with an empty key set (not a 404) so shared_py.security.JWKSClient has something to
hit once other services wire up verification against it.
"""

from __future__ import annotations

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_jwks_returns_empty_key_set(client: AsyncClient) -> None:
    response = await client.get("/.well-known/jwks.json")

    assert response.status_code == 200
    assert response.json() == {"keys": []}
