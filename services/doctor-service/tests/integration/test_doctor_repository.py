"""Integration tests for `SqlAlchemyDoctorRepository` against a real Postgres+pgvector
Testcontainer (no FastAPI layer) — the middle tier of the testing pyramid in
docs/architecture/08-backend-architecture.md."""

from __future__ import annotations

import uuid
from collections.abc import AsyncIterator

import pytest
import pytest_asyncio
from doctor_service.domain.models import Doctor
from doctor_service.infra.db.models import Base
from doctor_service.infra.db.repository import SqlAlchemyDoctorRepository
from doctor_service.infra.db.session import build_engine, build_session_factory
from shared_py.pagination import SortField
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession


@pytest_asyncio.fixture
async def session(postgres_container: str) -> AsyncIterator[AsyncSession]:
    engine = build_engine(postgres_container)
    async with engine.begin() as conn:
        # See tests/conftest.py's `app` fixture for why this is needed against a throwaway
        # Testcontainers database (pgvector isn't enabled by default the way the real
        # docker-compose init script enables it).
        await conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
        await conn.run_sync(Base.metadata.create_all)

    session_factory = build_session_factory(engine)
    async with session_factory() as db_session:
        yield db_session

    await engine.dispose()


@pytest.mark.asyncio
async def test_create_and_list_roundtrip(session: AsyncSession) -> None:
    repo = SqlAlchemyDoctorRepository(session)
    doctor = Doctor(
        id=uuid.uuid4(),
        name="Dr. Test",
        specialty="neurology",
        gender="female",
        city="kochi",
        rating=4.5,
    )

    created = await repo.create_doctor(doctor)
    assert created.id == doctor.id
    assert created.embedding is None

    items, total = await repo.list_doctors(
        specialty="neurology", city=None, offset=0, limit=20, sort=[]
    )
    assert total == 1
    assert items[0].name == "Dr. Test"
    assert items[0].rating == 4.5


@pytest.mark.asyncio
async def test_list_filters_return_empty_for_unmatched_specialty(session: AsyncSession) -> None:
    repo = SqlAlchemyDoctorRepository(session)

    items, total = await repo.list_doctors(
        specialty="unobtanium", city=None, offset=0, limit=20, sort=[]
    )

    assert items == []
    assert total == 0


@pytest.mark.asyncio
async def test_list_pagination_offset_and_limit(session: AsyncSession) -> None:
    repo = SqlAlchemyDoctorRepository(session)
    for i in range(3):
        await repo.create_doctor(
            Doctor(
                id=uuid.uuid4(),
                name=f"Dr. Ortho {i}",
                specialty="orthopedics",
                gender="male",
                city="pune",
            )
        )

    page_one, total = await repo.list_doctors(
        specialty="orthopedics", city="pune", offset=0, limit=2, sort=[]
    )
    page_two, _ = await repo.list_doctors(
        specialty="orthopedics", city="pune", offset=2, limit=2, sort=[]
    )

    assert total == 3
    assert len(page_one) == 2
    assert len(page_two) == 1


@pytest.mark.asyncio
async def test_list_sort_by_rating_descending(session: AsyncSession) -> None:
    repo = SqlAlchemyDoctorRepository(session)
    for name, rating in [("Dr. Low", 2.0), ("Dr. High", 4.9), ("Dr. Mid", 3.5)]:
        await repo.create_doctor(
            Doctor(
                id=uuid.uuid4(),
                name=name,
                specialty="pediatrics",
                gender="female",
                city="jaipur",
                rating=rating,
            )
        )

    items, _ = await repo.list_doctors(
        specialty="pediatrics",
        city=None,
        offset=0,
        limit=20,
        sort=[SortField(field="rating", descending=True)],
    )

    assert [d.name for d in items] == ["Dr. High", "Dr. Mid", "Dr. Low"]
