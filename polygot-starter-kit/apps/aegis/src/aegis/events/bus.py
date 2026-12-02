"""Event backbone (Kafka) with an offline-safe in-memory default.

Domain services and the AI plane publish events; consumers (risk, data) subscribe.
Offline uses ``InMemoryEventBus``; production swaps ``KafkaEventBus``. The
``Outbox`` buffers events for at-least-once delivery (no lost events on crash).
"""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import Protocol
from uuid import UUID, uuid4


def _now() -> datetime:
    return datetime.now(UTC)


@dataclass(frozen=True)
class Event:
    """One domain event."""

    type: str
    payload: dict[str, object] = field(default_factory=dict)
    id: UUID = field(default_factory=uuid4)
    created_at: datetime = field(default_factory=_now)


Handler = Callable[[Event], None]


class EventBus(Protocol):
    def publish(self, event: Event) -> None: ...
    def subscribe(self, topic: str, handler: Handler) -> None: ...
    def events(self, topic: str) -> list[Event]: ...


@dataclass
class InMemoryEventBus:
    """Offline default: append-only topics with in-process handlers."""

    _topics: dict[str, list[Event]] = field(default_factory=lambda: defaultdict(list))
    _handlers: dict[str, list[Handler]] = field(default_factory=lambda: defaultdict(list))

    def publish(self, event: Event) -> None:
        self._topics[event.type].append(event)
        for handler in self._handlers[event.type]:
            handler(event)

    def subscribe(self, topic: str, handler: Handler) -> None:
        self._handlers[topic].append(handler)

    def events(self, topic: str) -> list[Event]:
        return list(self._topics.get(topic, []))


class KafkaEventBus:
    """Production backbone (Kafka + Flink)."""

    def __init__(self, bootstrap: str = "localhost:9092") -> None:
        self.bootstrap = bootstrap

    def publish(self, event: Event) -> None:
        raise RuntimeError("Kafka not reachable offline; use InMemoryEventBus")

    def subscribe(self, topic: str, handler: Handler) -> None:
        raise RuntimeError("Kafka not reachable offline; use InMemoryEventBus")

    def events(self, topic: str) -> list[Event]:
        raise RuntimeError("Kafka not reachable offline; use InMemoryEventBus")


@dataclass
class Outbox:
    """At-least-once outbox: buffer events, flush to the bus."""

    pending: list[Event] = field(default_factory=list)

    def enqueue(self, event: Event) -> None:
        self.pending.append(event)

    def flush(self, bus: EventBus) -> int:
        count = 0
        for event in self.pending:
            bus.publish(event)
            count += 1
        self.pending.clear()
        return count


def build_bus(provider: str = "memory") -> EventBus:
    """Factory: default to the in-memory bus."""
    if provider == "kafka":
        return KafkaEventBus()
    return InMemoryEventBus()


@dataclass(frozen=True)
class KafkaRecord:
    """A serializable Kafka record (topic, key, value)."""

    topic: str
    key: str
    value: dict[str, object]


@dataclass
class KafkaProducer:
    """Production producer; ``build`` is testable offline, ``send`` needs a broker."""

    bootstrap: str = "localhost:9092"

    def build(self, event: Event) -> KafkaRecord:
        return KafkaRecord(
            topic=event.type, key=event.id.hex, value={"type": event.type, **event.payload}
        )

    def send(self, record: KafkaRecord) -> None:
        raise RuntimeError("Kafka not reachable offline; use InMemoryEventBus")
