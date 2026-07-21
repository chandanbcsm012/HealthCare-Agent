"""`/api/v1/onboarding-requests` — submit and look up hospital/doctor/lab onboarding requests.

Both routes require a verified bearer JWT (`shared_py.security.build_current_user_dependency`)
plus one of the admin roles (`shared_py.security.require_roles`). Milestone 0 has no real JWT
issuance/roles yet (see auth-service's placeholder `/.well-known/jwks.json`) — `get_current_user`
is exported at module level specifically so tests can override it with fake `TokenClaims` per
role scenario instead of minting real JWTs; see `tests/conftest.py`.
"""

from __future__ import annotations

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, status
from shared_py.security import TokenClaims, build_current_user_dependency, require_roles
from sqlalchemy.ext.asyncio import AsyncSession

from admin_portal_service.api.v1.schemas import (
    CreateOnboardingRequestRequest,
    OnboardingRequestResponse,
)
from admin_portal_service.config import get_settings
from admin_portal_service.domain.services import create_onboarding_request, get_onboarding_request
from admin_portal_service.infra.db.repository import SqlAlchemyOnboardingRequestRepository
from admin_portal_service.infra.db.session import get_session

router = APIRouter(prefix="/api/v1/onboarding-requests", tags=["onboarding"])

# Module-level so `tests/conftest.py` can put fake `TokenClaims` into
# `app.dependency_overrides[get_current_user]` per test case, without a real JWKS endpoint.
get_current_user = build_current_user_dependency(get_settings().auth_jwks_url)
require_admin_roles = require_roles(get_current_user, "platform_admin", "hospital_admin")


@router.post("", response_model=OnboardingRequestResponse, status_code=status.HTTP_201_CREATED)
async def create_onboarding_request_route(
    body: CreateOnboardingRequestRequest,
    session: Annotated[AsyncSession, Depends(get_session)],
    _current_user: Annotated[TokenClaims, Depends(require_admin_roles)],
) -> OnboardingRequestResponse:
    repository = SqlAlchemyOnboardingRequestRepository(session)
    request = await create_onboarding_request(
        repository, entity_type=body.entity_type, submitted_data=body.submitted_data
    )
    return OnboardingRequestResponse.from_domain(request)


@router.get("/{request_id}", response_model=OnboardingRequestResponse)
async def get_onboarding_request_route(
    request_id: UUID,
    session: Annotated[AsyncSession, Depends(get_session)],
    _current_user: Annotated[TokenClaims, Depends(require_admin_roles)],
) -> OnboardingRequestResponse:
    repository = SqlAlchemyOnboardingRequestRepository(session)
    request = await get_onboarding_request(repository, request_id)
    return OnboardingRequestResponse.from_domain(request)
