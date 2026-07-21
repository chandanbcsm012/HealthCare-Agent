"""Unit tests for `domain/services.py` against an in-memory fake repository — no DB, no I/O, per
the testing pyramid in docs/architecture/08-backend-architecture.md.
"""

from __future__ import annotations

import uuid
from datetime import UTC, datetime

import pytest
from auth_service.domain.models import User
from auth_service.domain.services import get_user, register_user
from shared_py.errors import NotFoundError


class FakeUserRepository:
    """Implements `auth_service.domain.repository.UserRepository` in memory."""

    def __init__(self) -> None:
        self._users: dict[uuid.UUID, User] = {}

    async def create(self, *, phone_number: str, email: str | None, family_id: str | None) -> User:
        user = User(
            id=uuid.uuid4(),
            phone_number=phone_number,
            email=email,
            family_id=family_id,
            created_at=datetime.now(UTC),
        )
        self._users[user.id] = user
        return user

    async def get_by_id(self, user_id: uuid.UUID) -> User | None:
        return self._users.get(user_id)


@pytest.mark.asyncio
async def test_register_user_returns_created_user() -> None:
    repository = FakeUserRepository()

    user = await register_user(
        repository, phone_number="+919876543210", email="a@example.com", family_id=None
    )

    assert user.phone_number == "+919876543210"
    assert user.email == "a@example.com"


@pytest.mark.asyncio
async def test_get_user_returns_existing_user() -> None:
    repository = FakeUserRepository()
    created = await register_user(
        repository, phone_number="+919876543211", email=None, family_id=None
    )

    fetched = await get_user(repository, created.id)

    assert fetched == created


@pytest.mark.asyncio
async def test_get_user_raises_not_found_for_missing_id() -> None:
    repository = FakeUserRepository()

    with pytest.raises(NotFoundError):
        await get_user(repository, uuid.uuid4())
