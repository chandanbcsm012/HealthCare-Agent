"""`/api/v1/recommendations`.

- `GET`: returns the stored `RecommendationItem`s for the most recent `RecommendationEvent`
  belonging to `user_id`, paginated per docs/architecture/05-api-conventions.md. If the user has
  no recommendation event yet, returns an empty `Page` rather than a 404 — not having received
  recommendations yet is an expected, non-error state.
- `POST`: seeding/testing endpoint — persists a `RecommendationEvent` + one or more
  `RecommendationItem`s exactly as given in the request body. Real generation logic (calling
  doctor-service/lab-service/appointment-service or an LLM to decide *what* to recommend) is
  explicitly out of scope for Milestone 0 and lands in Milestone 4.

TODO(milestone-1+): neither route verifies a JWT yet. Once this is called from an authenticated
frontend context, add `Depends(build_current_user_dependency(settings.auth_jwks_url))` (see
`shared_py.security`) and confirm the caller is authorized for the requested `user_id`, per
docs/architecture/06-security-model.md. Left unauthenticated for this Milestone 0 skeleton.
"""

from __future__ import annotations

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, status
from shared_py.pagination import Page, PageParams, page_params
from sqlalchemy.ext.asyncio import AsyncSession

from recommendation_service.api.v1.schemas import (
    CreateRecommendationRequest,
    CreateRecommendationResponse,
    RecommendationEventResponse,
    RecommendationItemResponse,
)
from recommendation_service.domain.models import NewRecommendationItem
from recommendation_service.domain.services import (
    create_recommendation_event,
    get_latest_recommendations,
)
from recommendation_service.infra.db.repository import SqlAlchemyRecommendationRepository
from recommendation_service.infra.db.session import get_session

router = APIRouter(prefix="/api/v1/recommendations", tags=["recommendations"])


@router.get("", response_model=Page[RecommendationItemResponse])
async def list_recommendations(
    user_id: UUID,
    session: Annotated[AsyncSession, Depends(get_session)],
    params: Annotated[PageParams, Depends(page_params)],
) -> Page[RecommendationItemResponse]:
    repository = SqlAlchemyRecommendationRepository(session)
    _event, items = await get_latest_recommendations(repository, user_id)

    responses = [RecommendationItemResponse.from_domain(item) for item in items]
    page_slice = responses[params.offset : params.offset + params.size]
    return Page.create(page_slice, total=len(responses), params=params)


@router.post("", response_model=CreateRecommendationResponse, status_code=status.HTTP_201_CREATED)
async def create_recommendation(
    body: CreateRecommendationRequest,
    session: Annotated[AsyncSession, Depends(get_session)],
) -> CreateRecommendationResponse:
    repository = SqlAlchemyRecommendationRepository(session)
    event, items = await create_recommendation_event(
        repository,
        user_id=body.user_id,
        context_type=body.context_type,
        items=[
            NewRecommendationItem(item_type=i.item_type, item_ref=i.item_ref, score=i.score)
            for i in body.items
        ],
    )
    return CreateRecommendationResponse(
        event=RecommendationEventResponse.from_domain(event),
        items=[RecommendationItemResponse.from_domain(item) for item in items],
    )
