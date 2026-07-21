"""Request/response Pydantic schemas for the `/api/v1/conversations` resource. Kept separate from
`domain/models.py` (the framework-free entity) so the wire shape can evolve independently of the
domain type.
"""

from __future__ import annotations

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field

from ai_conversation_service.domain.models import Conversation, Message


class CreateConversationRequest(BaseModel):
    user_id: UUID


class ConversationResponse(BaseModel):
    id: UUID
    user_id: UUID
    created_at: datetime

    @classmethod
    def from_domain(cls, conversation: Conversation) -> ConversationResponse:
        return cls(
            id=conversation.id, user_id=conversation.user_id, created_at=conversation.created_at
        )


class CreateMessageRequest(BaseModel):
    content: str = Field(min_length=1)


class MessageResponse(BaseModel):
    id: UUID
    conversation_id: UUID
    role: str
    content: str
    created_at: datetime

    @classmethod
    def from_domain(cls, message: Message) -> MessageResponse:
        return cls(
            id=message.id,
            conversation_id=message.conversation_id,
            role=message.role,
            content=message.content,
            created_at=message.created_at,
        )


class SendMessageResponse(BaseModel):
    """The persisted assistant reply, plus `clarification_needed` (the missing-slot name) if the
    graph ended the turn at `ask_clarification` rather than `respond` — lets the frontend show a
    distinct "waiting on you" affordance if it wants to, without parsing `message.content`."""

    message: MessageResponse
    clarification_needed: str | None = None
