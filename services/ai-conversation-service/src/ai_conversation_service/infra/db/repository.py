"""SQLAlchemy implementation of `domain.repository.ConversationRepository`, plus the thin
ORM-model <-> domain-model mapping functions referenced in
docs/architecture/08-backend-architecture.md.
"""

from __future__ import annotations

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ai_conversation_service.domain.models import Conversation, Message
from ai_conversation_service.infra.db.models import ConversationModel, MessageModel


def _conversation_to_domain(model: ConversationModel) -> Conversation:
    return Conversation(id=model.id, user_id=model.user_id, created_at=model.created_at)


def _message_to_domain(model: MessageModel) -> Message:
    return Message(
        id=model.id,
        conversation_id=model.conversation_id,
        role=model.role,
        content=model.content,
        created_at=model.created_at,
    )


class SqlAlchemyConversationRepository:
    """Implements `ai_conversation_service.domain.repository.ConversationRepository`."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def create_conversation(self, *, user_id: UUID) -> Conversation:
        model = ConversationModel(user_id=user_id)
        self._session.add(model)
        await self._session.commit()
        await self._session.refresh(model)
        return _conversation_to_domain(model)

    async def get_conversation(self, conversation_id: UUID) -> Conversation | None:
        result = await self._session.execute(
            select(ConversationModel).where(ConversationModel.id == conversation_id)
        )
        model = result.scalar_one_or_none()
        return _conversation_to_domain(model) if model is not None else None

    async def add_message(self, *, conversation_id: UUID, role: str, content: str) -> Message:
        model = MessageModel(conversation_id=conversation_id, role=role, content=content)
        self._session.add(model)
        await self._session.commit()
        await self._session.refresh(model)
        return _message_to_domain(model)

    async def list_messages(self, conversation_id: UUID) -> list[Message]:
        result = await self._session.execute(
            select(MessageModel)
            .where(MessageModel.conversation_id == conversation_id)
            .order_by(MessageModel.created_at)
        )
        return [_message_to_domain(model) for model in result.scalars().all()]
