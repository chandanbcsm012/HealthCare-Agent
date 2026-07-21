"""`/api/v1/appointments` — driving adapter: routers + request/response Pydantic schemas.

Milestone 0 scope only: create + get-by-id, no list/reschedule/cancel yet (those, plus the full
booking saga, land in Milestone 2 — see docs/architecture/03-data-flow/booking-flow.md). The one
piece of real business logic here is `Idempotency-Key` handling on create, per
docs/architecture/05-api-conventions.md ("Idempotency"): a repeated key returns the original
appointment (`200`) instead of creating a duplicate (`201`).
"""

from __future__ import annotations

from datetime import datetime
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Header, Response, status
from pydantic import BaseModel, Field
from shared_py.security import TokenClaims
from sqlalchemy.ext.asyncio import AsyncSession

from appointment_service.api.v1.dependencies import get_current_user
from appointment_service.domain.models import Appointment
from appointment_service.domain.services import create_appointment, get_appointment
from appointment_service.infra.db.repository import SqlAlchemyAppointmentRepository
from appointment_service.infra.db.session import get_db_session

router = APIRouter(prefix="/api/v1/appointments", tags=["appointments"])


class CreateAppointmentRequest(BaseModel):
    patient_id: UUID
    family_member_id: UUID | None = None
    service_type: str = Field(..., pattern="^(doctor|lab)$", description="'doctor' or 'lab'")
    provider_id: UUID = Field(..., description="doctor_id or lab_center_id, per service_type")
    scheduled_at: datetime


class AppointmentResponse(BaseModel):
    id: UUID
    patient_id: UUID
    family_member_id: UUID | None
    service_type: str
    provider_id: UUID
    scheduled_at: datetime
    status: str
    created_at: datetime

    @classmethod
    def from_domain(cls, appointment: Appointment) -> AppointmentResponse:
        return cls(
            id=appointment.id,
            patient_id=appointment.patient_id,
            family_member_id=appointment.family_member_id,
            service_type=appointment.service_type,
            provider_id=appointment.provider_id,
            scheduled_at=appointment.scheduled_at,
            status=appointment.status,
            created_at=appointment.created_at,
        )


@router.post("", response_model=AppointmentResponse)
async def create_appointment_endpoint(
    body: CreateAppointmentRequest,
    response: Response,
    session: Annotated[AsyncSession, Depends(get_db_session)],
    _current_user: Annotated[TokenClaims, Depends(get_current_user)],
    idempotency_key: Annotated[str | None, Header(alias="Idempotency-Key")] = None,
) -> AppointmentResponse:
    repository = SqlAlchemyAppointmentRepository(session)
    appointment, created = await create_appointment(
        repository,
        patient_id=body.patient_id,
        family_member_id=body.family_member_id,
        service_type=body.service_type,
        provider_id=body.provider_id,
        scheduled_at=body.scheduled_at,
        idempotency_key=idempotency_key,
    )
    response.status_code = status.HTTP_201_CREATED if created else status.HTTP_200_OK
    return AppointmentResponse.from_domain(appointment)


@router.get("/{appointment_id}", response_model=AppointmentResponse)
async def get_appointment_endpoint(
    appointment_id: UUID,
    session: Annotated[AsyncSession, Depends(get_db_session)],
    _current_user: Annotated[TokenClaims, Depends(get_current_user)],
) -> AppointmentResponse:
    repository = SqlAlchemyAppointmentRepository(session)
    appointment = await get_appointment(repository, appointment_id)
    return AppointmentResponse.from_domain(appointment)
