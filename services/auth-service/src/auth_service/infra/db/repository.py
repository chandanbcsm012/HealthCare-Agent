"""SQLAlchemy implementation of `domain.repository.UserRepository`, plus the thin
ORM-model <-> domain-model mapping function referenced in
docs/architecture/08-backend-architecture.md.
"""

from __future__ import annotations

from uuid import UUID

from shared_py.errors import ConflictError
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from auth_service.domain.models import User
from auth_service.infra.db.models import UserModel


def _to_domain(model: UserModel) -> User:
    return User(
        id=model.id,
        phone_number=model.phone_number,
        email=model.email,
        family_id=model.family_id,
        created_at=model.created_at,
    )


class SqlAlchemyUserRepository:
    """Implements `auth_service.domain.repository.UserRepository`."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def create(self, *, phone_number: str, email: str | None, family_id: str | None) -> User:
        model = UserModel(phone_number=phone_number, email=email, family_id=family_id)
        self._session.add(model)
        try:
            await self._session.commit()
        except IntegrityError as exc:
            await self._session.rollback()
            raise ConflictError(
                f"A user with phone number {phone_number} already exists",
                details={"phone_number": phone_number},
            ) from exc
        await self._session.refresh(model)
        return _to_domain(model)

    async def get_by_id(self, user_id: UUID) -> User | None:
        result = await self._session.execute(select(UserModel).where(UserModel.id == user_id))
        model = result.scalar_one_or_none()
        return _to_domain(model) if model is not None else None
