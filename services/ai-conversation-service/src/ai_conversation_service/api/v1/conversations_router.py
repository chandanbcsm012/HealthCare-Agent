"""`/api/v1/conversations` — create a conversation, and post messages into it.

`POST /api/v1/conversations/{id}/messages` is where persistence and the LangGraph invocation meet:
it persists the incoming user message, reloads the full message history from the DB (Milestone 0's
stand-in for LangGraph's own message-accumulation — see `graph/build.py`'s docstring on why
`MemorySaver` alone isn't relied on for cross-turn history yet), invokes the compiled graph keyed
by `thread_id=str(conversation_id)`, then persists the resulting assistant reply.
"""

from __future__ import annotations

from typing import Annotated, Any
from uuid import UUID

from fastapi import APIRouter, Depends, Request, status
from sqlalchemy.ext.asyncio import AsyncSession

from ai_conversation_service.api.v1.schemas import (
    ConversationResponse,
    CreateConversationRequest,
    CreateMessageRequest,
    MessageResponse,
    SendMessageResponse,
)
from ai_conversation_service.domain.services import (
    get_conversation_or_404,
    record_message,
    start_conversation,
)
from ai_conversation_service.graph.state import ConversationState
from ai_conversation_service.infra.db.repository import SqlAlchemyConversationRepository
from ai_conversation_service.infra.db.session import get_session

router = APIRouter(prefix="/api/v1/conversations", tags=["conversations"])


def get_conversation_repository(
    session: Annotated[AsyncSession, Depends(get_session)],
) -> SqlAlchemyConversationRepository:
    return SqlAlchemyConversationRepository(session)


def get_graph(request: Request) -> Any:
    """The compiled `conversation_graph`, built once at startup (`main.py`) and stored on
    `app.state.graph` — tests override `app.state.graph` directly to swap in a graph built with a
    fake `LLMProvider` (see `tests/conftest.py`), so this dependency needn't know about that."""
    return request.app.state.graph


@router.post("", response_model=ConversationResponse, status_code=status.HTTP_201_CREATED)
async def create_conversation(
    body: CreateConversationRequest,
    repository: Annotated[SqlAlchemyConversationRepository, Depends(get_conversation_repository)],
) -> ConversationResponse:
    conversation = await start_conversation(repository, user_id=body.user_id)
    return ConversationResponse.from_domain(conversation)


@router.post(
    "/{conversation_id}/messages",
    response_model=SendMessageResponse,
    status_code=status.HTTP_201_CREATED,
)
async def send_message(
    conversation_id: UUID,
    body: CreateMessageRequest,
    repository: Annotated[SqlAlchemyConversationRepository, Depends(get_conversation_repository)],
    graph: Annotated[Any, Depends(get_graph)],
) -> SendMessageResponse:
    conversation = await get_conversation_or_404(repository, conversation_id)

    await record_message(
        repository, conversation_id=conversation.id, role="user", content=body.content
    )
    history = await repository.list_messages(conversation.id)

    initial_state: ConversationState = {
        "messages": [{"role": m.role, "content": m.content} for m in history],
        "user_id": str(conversation.user_id),
        "family_context": None,
        "intent": None,
        "entities": {},
        "plan": None,
        "tool_results": [],
        "clarification_needed": None,
        "final_response": None,
    }
    result = await graph.ainvoke(
        initial_state, config={"configurable": {"thread_id": str(conversation.id)}}
    )

    final_response = result.get("final_response") or (
        "Sorry, I couldn't come up with a response — please try again."
    )
    assistant_message = await record_message(
        repository, conversation_id=conversation.id, role="assistant", content=final_response
    )
    return SendMessageResponse(
        message=MessageResponse.from_domain(assistant_message),
        clarification_needed=result.get("clarification_needed"),
    )
