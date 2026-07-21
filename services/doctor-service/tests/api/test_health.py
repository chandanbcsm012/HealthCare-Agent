"""Health endpoint tests. `/readyz` exercises the real `database` check (a `SELECT 1` against the
Testcontainers Postgres the `app`/`client` fixtures wire up) — see docs/architecture/05-api-
conventions.md ("Health & metrics")."""

from __future__ import annotations

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_healthz(client: AsyncClient) -> None:
    response = await client.get("/healthz")

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["service"] == "doctor-service"


@pytest.mark.asyncio
async def test_readyz_reports_database_healthy(client: AsyncClient) -> None:
    response = await client.get("/readyz")

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["checks"]["database"] is True
