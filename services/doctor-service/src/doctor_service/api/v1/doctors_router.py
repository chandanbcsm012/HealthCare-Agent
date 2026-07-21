"""Doctors resource router.

Milestone 0 scope: DB-backed paginated list (with `specialty`/`city` filters) and create.
Semantic/availability-aware search is Milestone 1 — see the `embedding` TODO in
`domain/models.py`. `POST` requires an authenticated caller via
`shared_py.security.build_current_user_dependency`; Auth Service's real JWKS doesn't exist until
Milestone 1, so tests override the `get_current_user` dependency exported below with
`app.dependency_overrides` rather than minting real JWTs.
"""

from __future__ import annotations

from typing import Annotated
from uuid import uuid4

from fastapi import APIRouter, Depends
from shared_py.pagination import Page, PageParams, page_params
from shared_py.security import TokenClaims, build_current_user_dependency
from sqlalchemy.ext.asyncio import AsyncSession

from doctor_service.api.v1.schemas import DoctorCreate, DoctorOut
from doctor_service.config import get_settings
from doctor_service.domain.models import Doctor
from doctor_service.domain.services import DoctorService
from doctor_service.infra.db.repository import SqlAlchemyDoctorRepository
from doctor_service.infra.db.session import get_session

router = APIRouter(prefix="/api/v1/doctors", tags=["doctors"])

# Built once at import time from the (cached) service settings. Real signature verification only
# ever happens if a test/deployment fails to override this dependency, so it deliberately doesn't
# require settings to be re-resolved per-request.
get_current_user = build_current_user_dependency(get_settings().auth_jwks_url)


def get_doctor_service(session: Annotated[AsyncSession, Depends(get_session)]) -> DoctorService:
    return DoctorService(SqlAlchemyDoctorRepository(session))


@router.get("", response_model=Page[DoctorOut])
async def list_doctors(
    params: Annotated[PageParams, Depends(page_params)],
    service: Annotated[DoctorService, Depends(get_doctor_service)],
    specialty: str | None = None,
    city: str | None = None,
) -> Page[DoctorOut]:
    doctors, total = await service.list_doctors(
        specialty=specialty,
        city=city,
        offset=params.offset,
        limit=params.size,
        sort=params.sort,
    )
    return Page.create(
        [DoctorOut.model_validate(doctor) for doctor in doctors], total=total, params=params
    )


@router.post("", response_model=DoctorOut, status_code=201)
async def create_doctor(
    payload: DoctorCreate,
    service: Annotated[DoctorService, Depends(get_doctor_service)],
    _current_user: Annotated[TokenClaims, Depends(get_current_user)],
) -> DoctorOut:
    doctor = Doctor(
        id=uuid4(),
        name=payload.name,
        specialty=payload.specialty,
        gender=payload.gender,
        city=payload.city,
        rating=payload.rating,
    )
    created = await service.create_doctor(doctor)
    return DoctorOut.model_validate(created)
