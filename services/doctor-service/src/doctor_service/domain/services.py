"""Application layer: orchestrates doctor use cases against a `DoctorRepository`.

Framework-free — no FastAPI or SQLAlchemy imports here. Milestone 0 is thin pass-through CRUD;
Milestone 1 adds real search/matching logic (ranking by embedding similarity, availability
filters) here rather than in the router.
"""

from __future__ import annotations

from shared_py.pagination import SortField

from doctor_service.domain.models import Doctor
from doctor_service.domain.repository import DoctorRepository


class DoctorService:
    def __init__(self, repository: DoctorRepository) -> None:
        self._repository = repository

    async def list_doctors(
        self,
        *,
        specialty: str | None,
        city: str | None,
        offset: int,
        limit: int,
        sort: list[SortField] | None = None,
    ) -> tuple[list[Doctor], int]:
        return await self._repository.list_doctors(
            specialty=specialty, city=city, offset=offset, limit=limit, sort=sort or []
        )

    async def create_doctor(self, doctor: Doctor) -> Doctor:
        return await self._repository.create_doctor(doctor)
