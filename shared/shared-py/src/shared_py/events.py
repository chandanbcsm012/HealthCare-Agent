"""Event envelope + thin Kafka (Redpanda-compatible) producer/consumer wrappers.

Topic naming convention: `healthcare.<bounded-context>.<event-name>.v<N>` — see
docs/architecture/04-event-catalog.md. Domain payload schemas are owned by the producing
service; this module only owns the envelope and transport plumbing.
"""

from __future__ import annotations

import re
import uuid
from collections.abc import Awaitable, Callable
from datetime import UTC, datetime
from typing import Any

import structlog
from aiokafka import AIOKafkaConsumer, AIOKafkaProducer
from pydantic import BaseModel, Field

logger = structlog.get_logger()

TOPIC_PATTERN = re.compile(r"^healthcare\.[a-z0-9-]+\.[a-z0-9-]+\.v\d+$")


def validate_topic_name(topic: str) -> None:
    if not TOPIC_PATTERN.match(topic):
        raise ValueError(
            f"Invalid topic name '{topic}'. Expected 'healthcare.<context>.<event>.v<N>' "
            "e.g. 'healthcare.appointment.booked.v1'."
        )


class EventEnvelope[PayloadT: BaseModel](BaseModel):
    event_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    event_type: str
    version: int = 1
    occurred_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    producer: str
    correlation_id: str | None = None
    payload: PayloadT


class EventProducer:
    """Thin async wrapper over AIOKafkaProducer. Use `FakeEventProducer` (shared_py.testing) in
    unit tests instead of a real broker."""

    def __init__(self, *, bootstrap_servers: str, service_name: str) -> None:
        self._bootstrap_servers = bootstrap_servers
        self._service_name = service_name
        self._producer: AIOKafkaProducer | None = None

    async def start(self) -> None:
        self._producer = AIOKafkaProducer(bootstrap_servers=self._bootstrap_servers)
        await self._producer.start()

    async def stop(self) -> None:
        if self._producer is not None:
            await self._producer.stop()

    async def publish(
        self, topic: str, envelope: EventEnvelope[Any], *, key: str | None = None
    ) -> None:
        validate_topic_name(topic)
        if self._producer is None:
            raise RuntimeError("EventProducer.start() must be called before publish()")
        value = envelope.model_dump_json().encode("utf-8")
        await self._producer.send_and_wait(
            topic, value=value, key=key.encode("utf-8") if key else None
        )
        logger.info(
            "event_published",
            topic=topic,
            event_type=envelope.event_type,
            event_id=envelope.event_id,
        )


EventHandler = Callable[[bytes], Awaitable[None]]


class EventConsumer:
    """Thin async wrapper over AIOKafkaConsumer with a dead-letter-queue escape hatch: if
    `handler` raises after `max_retries`, the raw message is republished to `<topic>.dlq`."""

    def __init__(
        self,
        *,
        topics: list[str],
        bootstrap_servers: str,
        group_id: str,
        max_retries: int = 3,
    ) -> None:
        for topic in topics:
            validate_topic_name(topic)
        self._topics = topics
        self._bootstrap_servers = bootstrap_servers
        self._group_id = group_id
        self._max_retries = max_retries
        self._consumer: AIOKafkaConsumer | None = None
        self._producer: AIOKafkaProducer | None = None

    async def start(self) -> None:
        self._consumer = AIOKafkaConsumer(
            *self._topics,
            bootstrap_servers=self._bootstrap_servers,
            group_id=self._group_id,
            enable_auto_commit=False,
        )
        await self._consumer.start()
        self._producer = AIOKafkaProducer(bootstrap_servers=self._bootstrap_servers)
        await self._producer.start()

    async def stop(self) -> None:
        if self._consumer is not None:
            await self._consumer.stop()
        if self._producer is not None:
            await self._producer.stop()

    async def run(self, handler: EventHandler) -> None:
        if self._consumer is None:
            raise RuntimeError("EventConsumer.start() must be called before run()")
        async for message in self._consumer:
            attempt = 0
            while True:
                try:
                    await handler(message.value)
                    await self._consumer.commit()
                    break
                except Exception as exc:  # noqa: BLE001 - deliberately broad, routes to DLQ
                    attempt += 1
                    logger.warning(
                        "event_handler_failed", topic=message.topic, attempt=attempt, error=str(exc)
                    )
                    if attempt >= self._max_retries:
                        await self._send_to_dlq(message.topic, message.value)
                        await self._consumer.commit()
                        break

    async def _send_to_dlq(self, topic: str, value: bytes) -> None:
        if self._producer is None:
            return
        dlq_topic = f"{topic}.dlq"
        await self._producer.send_and_wait(dlq_topic, value=value)
        logger.error("event_sent_to_dlq", original_topic=topic, dlq_topic=dlq_topic)
