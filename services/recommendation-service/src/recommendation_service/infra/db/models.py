"""SQLAlchemy ORM models — separate from `domain/models.py` (the framework-free entity business
logic operates on). See docs/architecture/08-backend-architecture.md ("Why domain models != ORM
models").

Milestone 0 maps the two tables in the ERD (see
docs/architecture/10-database-schema.md#recommendation-service-recommendation_db-pgvector-enabled):
`recommendation_events` and `recommendation_items`. `recommendation_db` has the `pgvector`
extension enabled for future semantic-similarity work (e.g. embedding-based "similar doctors"
recommendations in Milestone 4) but neither table needs a `vector` column yet, so this migration
doesn't touch the extension at all.
"""

from __future__ import annotations

import uuid
from datetime import datetime

from sqlalchemy import DateTime, Float, ForeignKey, String
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
from sqlalchemy.sql import func


class Base(DeclarativeBase):
    pass


class RecommendationEventModel(Base):
    __tablename__ = "recommendation_events"

    id: Mapped[uuid.UUID] = mapped_column(
        PGUUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    user_id: Mapped[uuid.UUID] = mapped_column(PGUUID(as_uuid=True), nullable=False, index=True)
    context_type: Mapped[str] = mapped_column(String(32), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    items: Mapped[list[RecommendationItemModel]] = relationship(
        back_populates="event",
        cascade="all, delete-orphan",
        lazy="selectin",
    )


class RecommendationItemModel(Base):
    __tablename__ = "recommendation_items"

    id: Mapped[uuid.UUID] = mapped_column(
        PGUUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    recommendation_event_id: Mapped[uuid.UUID] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("recommendation_events.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    item_type: Mapped[str] = mapped_column(String(32), nullable=False)
    item_ref: Mapped[uuid.UUID] = mapped_column(PGUUID(as_uuid=True), nullable=False)
    score: Mapped[float] = mapped_column(Float, nullable=False)

    event: Mapped[RecommendationEventModel] = relationship(back_populates="items")
