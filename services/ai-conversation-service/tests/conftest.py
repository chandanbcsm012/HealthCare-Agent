"""Shared fixtures for ai-conversation-service's test suite.

`app`/`client` spin up a real Testcontainers Postgres (`shared_py.testing.postgres_container`),
point `Settings.database_url` at it, create the schema directly from the ORM metadata (Milestone
0 has a single migration so this is equivalent to `alembic upgrade head` without shelling out to
the alembic CLI from within the test process), build the app via `create_app()`, and then replace
the real-Ollama-backed graph `create_app()` builds at startup with one wired to a deterministic
`FakeLLMProvider` — so API tests never require a live Ollama instance either (only the graph's
LLM calls are faked; DB access is real, against the throwaway container).
"""

from __future__ import annotations

import os
from collections.abc import AsyncGenerator
from typing import TYPE_CHECKING

import pytest_asyncio
from httpx import AsyncClient

# Re-exporting this fixture (rather than just importing the module) is what makes pytest see it
# as a fixture named `postgres_container` usable by name in this file and in every test module
# under tests/.
from shared_py.testing import build_async_client, postgres_container  # noqa: F401

from tests.fakes import FakeLLMProvider

if TYPE_CHECKING:
    from fastapi import FastAPI


@pytest_asyncio.fixture
async def app(postgres_container: str) -> AsyncGenerator[FastAPI, None]:  # noqa: F811
    # Point this process's Settings at the throwaway container *before* anything imports
    # ai_conversation_service.config / ai_conversation_service.infra.db.session, then clear their
    # lru_caches in case an earlier test (or the `ai_conversation_service.main` module import
    # itself) already cached a different engine/settings instance.
    os.environ["DATABASE_URL"] = postgres_container

    from ai_conversation_service.config import get_settings
    from ai_conversation_service.infra.db.models import Base
    from ai_conversation_service.infra.db.session import get_engine

    get_settings.cache_clear()
    get_engine.cache_clear()

    from ai_conversation_service.graph.build import build_conversation_graph
    from ai_conversation_service.main import create_app

    fastapi_app = create_app()
    fastapi_app.state.graph = build_conversation_graph(
        FakeLLMProvider(
            intent="FIND_DOCTOR",
            entities={"specialty": "cardiologist", "city": "Bengaluru"},
            reply="Dr. Rao is a highly-rated cardiologist in Bengaluru — want to book?",
        )
    )

    engine = get_engine()
    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)

    yield fastapi_app

    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.drop_all)
    await engine.dispose()
    get_settings.cache_clear()
    get_engine.cache_clear()


@pytest_asyncio.fixture
async def client(app: FastAPI) -> AsyncGenerator[AsyncClient, None]:
    async with await build_async_client(app) as async_client:
        yield async_client
