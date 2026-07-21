"""`/healthz` is a pure liveness probe (see shared_py.health.build_health_router) — always 200
regardless of DB state, but we still build the app against a real Postgres via the shared `app`
fixture for consistency with the rest of the API test suite.
"""

from __future__ import annotations

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_healthz_returns_ok(client: AsyncClient) -> None:
    response = await client.get("/healthz")

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["service"] == "ai-conversation-service"


@pytest.mark.asyncio
async def test_readyz_reports_database_healthy(client: AsyncClient) -> None:
    response = await client.get("/readyz")

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["checks"]["database"] is True
