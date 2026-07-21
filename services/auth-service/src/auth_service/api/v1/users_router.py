"""`/api/v1/users` — registration + lookup by id.

Unauthenticated by design: auth-service is the JWT *issuer*, not a verifier of itself (see
docs/architecture/05-api-conventions.md and docs/architecture/06-security-model.md). Downstream
services verify tokens issued here via `shared_py.security.build_current_user_dependency`.
"""

from __future__ import annotations

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from auth_service.api.v1.schemas import RegisterUserRequest, UserResponse
from auth_service.domain.services import get_user, register_user
from auth_service.infra.db.repository import SqlAlchemyUserRepository
from auth_service.infra.db.session import get_session

router = APIRouter(prefix="/api/v1/users", tags=["users"])


@router.post("", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def create_user(
    body: RegisterUserRequest,
    session: Annotated[AsyncSession, Depends(get_session)],
) -> UserResponse:
    repository = SqlAlchemyUserRepository(session)
    user = await register_user(
        repository,
        phone_number=body.phone_number,
        email=body.email,
        family_id=body.family_id,
    )
    return UserResponse.from_domain(user)


@router.get("/{user_id}", response_model=UserResponse)
async def get_user_by_id(
    user_id: UUID,
    session: Annotated[AsyncSession, Depends(get_session)],
) -> UserResponse:
    repository = SqlAlchemyUserRepository(session)
    user = await get_user(repository, user_id)
    return UserResponse.from_domain(user)
