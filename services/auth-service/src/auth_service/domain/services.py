"""Use-case orchestration (the "application layer"). Framework-free: routers call these
functions and translate the result/raised `AppError` into an HTTP response.
"""

from __future__ import annotations

from uuid import UUID

from shared_py.errors import NotFoundError

from auth_service.domain.models import User
from auth_service.domain.repository import UserRepository


async def register_user(
    repository: UserRepository,
    *,
    phone_number: str,
    email: str | None,
    family_id: str | None,
) -> User:
    """Create a new user. Duplicate `phone_number` raises `shared_py.errors.ConflictError` —
    raised by the repository implementation, which is closest to the unique-constraint
    violation it maps from.
    """
    return await repository.create(phone_number=phone_number, email=email, family_id=family_id)


async def get_user(repository: UserRepository, user_id: UUID) -> User:
    user = await repository.get_by_id(user_id)
    if user is None:
        raise NotFoundError(f"User {user_id} not found", details={"user_id": str(user_id)})
    return user
