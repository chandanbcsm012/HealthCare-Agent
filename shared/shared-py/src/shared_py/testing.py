"""Shared pytest fixtures/helpers. Import from a service's `conftest.py`:

    from shared_py.testing import FakeEventProducer, test_client

Testcontainers-based Postgres fixture requires the `shared-py[testing]` extra.
"""

from __future__ import annotations

from collections.abc import Generator
from typing import TYPE_CHECKING, Any

import pytest
from httpx import ASGITransport, AsyncClient

from shared_py.events import EventEnvelope

if TYPE_CHECKING:
    from fastapi import FastAPI


class FakeEventProducer:
    """Drop-in replacement for `EventProducer` in unit tests: records published events in
    memory instead of talking to a real broker."""

    def __init__(self) -> None:
        self.published: list[tuple[str, EventEnvelope[Any], str | None]] = []

    async def start(self) -> None:
        return None

    async def stop(self) -> None:
        return None

    async def publish(
        self, topic: str, envelope: EventEnvelope[Any], *, key: str | None = None
    ) -> None:
        self.published.append((topic, envelope, key))


@pytest.fixture
def fake_event_producer() -> FakeEventProducer:
    return FakeEventProducer()


async def build_async_client(app: FastAPI, *, base_url: str = "http://testserver") -> AsyncClient:
    """Use inside a service's own fixture:

    @pytest.fixture
    async def client(app):
        async with await build_async_client(app) as c:
            yield c
    """
    transport = ASGITransport(app=app)
    return AsyncClient(transport=transport, base_url=base_url)


@pytest.fixture
def postgres_container() -> Generator[str, None, None]:
    """Spins up a throwaway Postgres+pgvector container and yields its connection URL. Requires
    the `shared-py[testing]` extra (testcontainers)."""
    try:
        from testcontainers.postgres import PostgresContainer
    except ImportError as exc:  # pragma: no cover - exercised only when extra is missing
        raise RuntimeError(
            "testcontainers not installed. Add the extra: shared-py[testing]"
        ) from exc

    with PostgresContainer("pgvector/pgvector:pg16") as container:
        # PostgresContainer defaults to a psycopg2 (sync) driver in the URL it returns; every
        # service uses SQLAlchemy's async engine, so request the asyncpg driver explicitly rather
        # than string-replacing a "postgresql://" prefix that was never actually there.
        yield container.get_connection_url(driver="asyncpg")
