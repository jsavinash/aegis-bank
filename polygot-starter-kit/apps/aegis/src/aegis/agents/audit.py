"""Immutable, append-only audit log (Pillar 6 / compliance).

Every consequential action produces an ``AuditEvent`` written to an append-only
sink. Offline uses ``InMemoryAuditSink``; production swaps ``PostgresAuditSink``
(insert-only table ``audit_events``) without changing callers. There is no update
or delete API — the log is reconstructable evidence.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import Protocol
from uuid import UUID, uuid4


def _now() -> datetime:
    return datetime.now(UTC)


@dataclass(frozen=True)
class AuditEvent:
    """One immutable audit record."""

    action: str
    resource: str
    actor: str = "system"
    metadata: dict[str, object] = field(default_factory=dict)
    id: UUID = field(default_factory=uuid4)
    created_at: datetime = field(default_factory=_now)


class AuditSink(Protocol):
    def append(self, event: AuditEvent) -> None: ...
    def for_resource(self, resource: str) -> list[AuditEvent]: ...


@dataclass
class InMemoryAuditSink:
    """Offline default: append-only in-memory log."""

    _events: list[AuditEvent] = field(default_factory=list)

    def append(self, event: AuditEvent) -> None:
        self._events.append(event)

    def for_resource(self, resource: str) -> list[AuditEvent]:
        return [e for e in self._events if e.resource == resource]

    def all(self) -> list[AuditEvent]:
        return list(self._events)


class PostgresAuditSink:
    """Production sink: insert-only ``audit_events`` table."""

    def append(self, event: AuditEvent) -> None:
        raise RuntimeError("Postgres audit sink not configured offline; use InMemoryAuditSink")

    def for_resource(self, resource: str) -> list[AuditEvent]:
        raise RuntimeError("Postgres audit sink not configured offline; use InMemoryAuditSink")


def build_audit_sink(provider: str = "memory") -> AuditSink:
    """Factory: default to the in-memory append-only sink."""
    if provider == "postgres":
        return PostgresAuditSink()
    return InMemoryAuditSink()
