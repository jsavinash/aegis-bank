"""Observability (Pillar 6): tracing spans with Langfuse/OTel export.

``InMemoryTracer`` records spans offline (default). ``LangfuseTracer`` posts to the
Langfuse ingestion API; ``OTelTracer`` posts OTLP/HTTP JSON to a collector. Both
are real HTTP clients (urllib, no extra deps) and wrap network errors.
"""

from __future__ import annotations

import base64
import json
import time
import urllib.error
import urllib.request
from collections.abc import Iterator
from contextlib import AbstractContextManager, contextmanager
from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import Protocol


def _send(url: str, payload: dict[str, object], headers: dict[str, str] | None = None) -> None:
    """POST JSON, ignoring the response body; wrap network errors."""
    data = json.dumps(payload).encode("utf-8")
    merged = {"Content-Type": "application/json", **(headers or {})}
    request = urllib.request.Request(url, data=data, headers=merged, method="POST")
    try:
        with urllib.request.urlopen(request, timeout=10.0) as response:  # noqa: S310
            response.read()
    except (urllib.error.URLError, TimeoutError) as exc:
        raise RuntimeError(f"observability backend unreachable at {url}: {exc}") from exc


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


@dataclass
class LangfuseTracer:
    """Production LLM tracing (Langfuse ingestion API)."""

    public_key: str = ""
    secret_key: str = ""
    base_url: str = "http://localhost:3000"

    def _headers(self) -> dict[str, str]:
        token = base64.b64encode(f"{self.public_key}:{self.secret_key}".encode()).decode()
        return {"Authorization": f"Basic {token}"}

    @contextmanager
    def span(self, name: str) -> Iterator[None]:
        start = time.time()
        try:
            yield
        finally:
            _send(
                f"{self.base_url}/api/public/ingestion",
                {
                    "batch": [
                        {
                            "id": name,
                            "type": "trace-create",
                            "timestamp": datetime.now(UTC).isoformat(),
                            "body": {"name": name, "duration": time.time() - start},
                        }
                    ]
                },
                self._headers(),
            )

    def log(self, event: str, **fields: object) -> None:
        _send(
            f"{self.base_url}/api/public/ingestion",
            {"batch": [{"id": event, "type": "span-create", "body": {"name": event, **fields}}]},
            self._headers(),
        )


@dataclass
class OTelTracer:
    """Production traces (OTLP/HTTP JSON collector)."""

    endpoint: str = "http://localhost:4318"

    @contextmanager
    def span(self, name: str) -> Iterator[None]:
        start = time.time_ns()
        try:
            yield
        finally:
            _send(
                f"{self.endpoint}/v1/traces",
                {
                    "resourceSpans": [
                        {
                            "resource": {
                                "attributes": [
                                    {"key": "service.name", "value": {"stringValue": "aegis"}}
                                ]
                            },
                            "scopeSpans": [
                                {
                                    "spans": [
                                        {
                                            "traceId": "0" * 32,
                                            "spanId": "0" * 16,
                                            "name": name,
                                            "startTimeUnixNano": start,
                                            "endTimeUnixNano": time.time_ns(),
                                        }
                                    ]
                                }
                            ],
                        }
                    ]
                },
            )

    def log(self, event: str, **fields: object) -> None:
        _send(
            f"{self.endpoint}/v1/logs",
            {"resourceLogs": [{"scopeLogs": [{"logRecords": [{"body": {"stringValue": event}}]}]}]},
        )


def build_tracer(provider: str = "memory") -> Tracer:
    """Factory: default to the in-memory tracer."""
    if provider == "langfuse":
        return LangfuseTracer()
    if provider == "otel":
        return OTelTracer()
    return InMemoryTracer()
