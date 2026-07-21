"""Use-case orchestration (the "application layer"). Framework-free: the API router calls these
functions and translates the result/raised `AppError` into an HTTP response. The LangGraph
invocation itself lives in `graph/` and is deliberately *not* wrapped here — the router owns
stitching persistence + graph invocation together, since the graph's `thread_id` is the
conversation id and the router is where that identity is known.
"""

from __future__ import annotations

from uuid import UUID

from shared_py.errors import NotFoundError

from ai_conversation_service.domain.models import Conversation, Message
from ai_conversation_service.domain.repository import ConversationRepository


async def start_conversation(repository: ConversationRepository, *, user_id: UUID) -> Conversation:
    return await repository.create_conversation(user_id=user_id)


async def get_conversation_or_404(
    repository: ConversationRepository, conversation_id: UUID
) -> Conversation:
    conversation = await repository.get_conversation(conversation_id)
    if conversation is None:
        raise NotFoundError(
            f"Conversation {conversation_id} not found",
            details={"conversation_id": str(conversation_id)},
        )
    return conversation


async def record_message(
    repository: ConversationRepository, *, conversation_id: UUID, role: str, content: str
) -> Message:
    return await repository.add_message(conversation_id=conversation_id, role=role, content=content)
