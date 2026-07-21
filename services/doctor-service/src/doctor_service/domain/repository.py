"""Repository `Protocol` the domain/application layer depends on.

`infra/db/repository.py` provides the real SQLAlchemy implementation; `domain/services.py` (and
its unit tests) only ever depend on this Protocol, never on SQLAlchemy directly — see
docs/architecture/08-backend-architecture.md ("Dependency direction").
"""

from __future__ import annotations

from typing import Protocol

from shared_py.pagination import SortField

from doctor_service.domain.models import Doctor


class DoctorRepository(Protocol):
    async def list_doctors(
        self,
        *,
        specialty: str | None,
        city: str | None,
        offset: int,
        limit: int,
        sort: list[SortField],
    ) -> tuple[list[Doctor], int]:
        """Returns (page of doctors, total matching count) for the given filters. Unknown/
        unsupported `sort` fields are ignored rather than erroring; falls back to name ascending
        when `sort` is empty."""
        ...

    async def create_doctor(self, doctor: Doctor) -> Doctor: ...
