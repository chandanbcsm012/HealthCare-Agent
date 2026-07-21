"""Repository Protocol that `infra/db/repository.py` implements. `domain/services.py` depends
only on this Protocol, never on SQLAlchemy directly — see
docs/architecture/08-backend-architecture.md ("Dependency direction").
"""

from __future__ import annotations

from typing import Protocol
from uuid import UUID

from ai_conversation_service.domain.models import Conversation, Message


class ConversationRepository(Protocol):
    async def create_conversation(self, *, user_id: UUID) -> Conversation: ...

    async def get_conversation(self, conversation_id: UUID) -> Conversation | None: ...

    async def add_message(self, *, conversation_id: UUID, role: str, content: str) -> Message: ...

    async def list_messages(self, conversation_id: UUID) -> list[Message]: ...
