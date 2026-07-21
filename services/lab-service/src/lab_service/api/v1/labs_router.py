"""`/api/v1/labs` — lab center list/create.

Milestone 0 covers the `LabCenter` CRUD subset (list + create) needed to scaffold the service end
to end. Get-by-id/update/delete, `LabPackage`/`PackagePricing` nested resources, and
`LabAvailabilitySlot` booking land in Milestone 1 (see docs/services/lab-service/README.md).
"""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, Query, status
from shared_py.pagination import Page, PageParams, page_params

from lab_service.api.deps import CurrentUser, DbSession
from lab_service.api.v1.schemas import LabCenterCreate, LabCenterResponse
from lab_service.domain.services import LabCenterService
from lab_service.infra.db.repository import SqlAlchemyLabCenterRepository

router = APIRouter(prefix="/api/v1/labs", tags=["labs"])


def _build_service(session: DbSession) -> LabCenterService:
    return LabCenterService(SqlAlchemyLabCenterRepository(session))


@router.get("", response_model=Page[LabCenterResponse])
async def list_labs(
    session: DbSession,
    params: Annotated[PageParams, Depends(page_params)],
    city: Annotated[str | None, Query(description="Filter by city")] = None,
) -> Page[LabCenterResponse]:
    service = _build_service(session)
    page = await service.list_lab_centers(params, city=city)
    return Page[LabCenterResponse](
        items=[LabCenterResponse.model_validate(item) for item in page.items],
        page=page.page,
        size=page.size,
        total=page.total,
        total_pages=page.total_pages,
    )


@router.post("", response_model=LabCenterResponse, status_code=status.HTTP_201_CREATED)
async def create_lab(
    payload: LabCenterCreate,
    session: DbSession,
    current_user: CurrentUser,
) -> LabCenterResponse:
    service = _build_service(session)
    lab_center = await service.create_lab_center(
        name=payload.name,
        city=payload.city,
        home_collection_available=payload.home_collection_available,
    )
    return LabCenterResponse.model_validate(lab_center)
