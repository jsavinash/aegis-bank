"""Observability (Pillar 6): tracing spans with Langfuse/OTel adapters.

``InMemoryTracer`` records spans offline; production adapters (Langfuse, OTel)
lazily import their SDK. The tracer is a context manager so it can wrap any step.
"""

from __future__ import annotations

from collections.abc import Iterator
from contextlib import AbstractContextManager, contextmanager
from dataclasses import dataclass, field
from typing import Protocol


class Tracer(Protocol):
    def span(self, name: str) -> AbstractContextManager[None]: ...
    def log(self, event: str, **fields: object) -> None: ...


@dataclass
class InMemoryTracer:
    """Offline default: keeps a list of spans/events."""

    spans: list[str] = field(default_factory=list)
    events: list[str] = field(default_factory=list)

    @contextmanager
    def span(self, name: str) -> Iterator[None]:
        self.spans.append(name)
        yield

    def log(self, event: str, **fields: object) -> None:
        self.events.append(event)


class LangfuseTracer:
    """Production LLM tracing (Langfuse)."""

    def __init__(self, public_key: str = "", secret_key: str = "") -> None:
        self.public_key = public_key
        self.secret_key = secret_key

    @contextmanager
    def span(self, name: str) -> Iterator[None]:
        raise RuntimeError("Langfuse not configured offline; use InMemoryTracer")

    def log(self, event: str, **fields: object) -> None:
        raise RuntimeError("Langfuse not configured offline; use InMemoryTracer")


class OTelTracer:
    """Production traces/metrics (OpenTelemetry)."""

    @contextmanager
    def span(self, name: str) -> Iterator[None]:
        raise RuntimeError("OTel exporter not configured offline; use InMemoryTracer")

    def log(self, event: str, **fields: object) -> None:
        raise RuntimeError("OTel exporter not configured offline; use InMemoryTracer")


def build_tracer(provider: str = "memory") -> Tracer:
    """Factory: default to the in-memory tracer."""
    if provider == "langfuse":
        return LangfuseTracer()
    if provider == "otel":
        return OTelTracer()
    return InMemoryTracer()
