"""SQLAlchemy ORM models — separate from `domain/models.py` (plain dataclasses business logic
operates on). See docs/architecture/08-backend-architecture.md ("Why domain models != ORM
models").

Milestone 0 maps `conversations` and `messages` only. Per docs/architecture/10-database-schema.md
(ai-conversation-service section) the full schema also has:
  - a `vector embedding` column on `messages` (pgvector, for long-history semantic recall), and
  - a `LANGGRAPH_CHECKPOINTS` table for a Postgres-backed LangGraph checkpointer.
Both are deliberately deferred: this milestone uses LangGraph's in-memory `MemorySaver`
(`graph/build.py`) rather than a Postgres-backed checkpointer, and semantic recall over history
isn't needed until the graph does more than single-turn tool planning. TODO(milestone-3): add the
`embedding` column + a `LangGraphCheckpointModel` (or swap to `langgraph-checkpoint-postgres`)
once a Postgres-backed checkpointer is warranted.
"""

from __future__ import annotations

import uuid
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, String, Text
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
from sqlalchemy.sql import func


class Base(DeclarativeBase):
    pass


class ConversationModel(Base):
    __tablename__ = "conversations"

    id: Mapped[uuid.UUID] = mapped_column(
        PGUUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    user_id: Mapped[uuid.UUID] = mapped_column(PGUUID(as_uuid=True), nullable=False, index=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    messages: Mapped[list[MessageModel]] = relationship(
        back_populates="conversation",
        cascade="all, delete-orphan",
        order_by="MessageModel.created_at",
    )


class MessageModel(Base):
    __tablename__ = "messages"

    id: Mapped[uuid.UUID] = mapped_column(
        PGUUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    conversation_id: Mapped[uuid.UUID] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("conversations.id"), nullable=False, index=True
    )
    role: Mapped[str] = mapped_column(String(16), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    conversation: Mapped[ConversationModel] = relationship(back_populates="messages")
