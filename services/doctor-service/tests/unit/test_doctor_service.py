"""Unit tests for `DoctorService` — no I/O, uses an in-memory fake repository. The fast, bottom
tier of the testing pyramid in docs/architecture/08-backend-architecture.md."""

from __future__ import annotations

import uuid

import pytest
from doctor_service.domain.models import Doctor
from doctor_service.domain.services import DoctorService
from shared_py.pagination import SortField


class FakeDoctorRepository:
    def __init__(self) -> None:
        self.saved: list[Doctor] = []

    async def list_doctors(
        self,
        *,
        specialty: str | None,
        city: str | None,
        offset: int,
        limit: int,
        sort: list[SortField],
    ) -> tuple[list[Doctor], int]:
        matches = [
            d
            for d in self.saved
            if (specialty is None or d.specialty == specialty) and (city is None or d.city == city)
        ]
        for sort_field in reversed(sort):
            if sort_field.field in {"name", "specialty", "city", "rating"}:
                matches.sort(
                    key=lambda d: getattr(d, sort_field.field), reverse=sort_field.descending
                )
        return matches[offset : offset + limit], len(matches)

    async def create_doctor(self, doctor: Doctor) -> Doctor:
        self.saved.append(doctor)
        return doctor


@pytest.mark.asyncio
async def test_create_doctor_delegates_to_repository() -> None:
    repo = FakeDoctorRepository()
    service = DoctorService(repo)
    doctor = Doctor(id=uuid.uuid4(), name="Dr. Unit", specialty="ent", gender="male", city="noida")

    created = await service.create_doctor(doctor)

    assert created is doctor
    assert repo.saved == [doctor]


@pytest.mark.asyncio
async def test_list_doctors_filters_and_paginates() -> None:
    repo = FakeDoctorRepository()
    service = DoctorService(repo)
    for i in range(5):
        await repo.create_doctor(
            Doctor(id=uuid.uuid4(), name=f"Dr. {i}", specialty="gp", gender="male", city="pune")
        )
    await repo.create_doctor(
        Doctor(id=uuid.uuid4(), name="Dr. Other City", specialty="gp", gender="male", city="delhi")
    )

    items, total = await service.list_doctors(specialty="gp", city="pune", offset=0, limit=2)

    assert total == 5
    assert len(items) == 2
