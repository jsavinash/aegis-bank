"""Flink-style stream processing (offline, deterministic).

A ``StreamProcessor`` consumes events and emits windowed aggregates — the same
shape a Flink job produces. Production runs on Kafka + Flink; this is the offline
equivalent with identical semantics.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime

from .bus import Event


def _window_start(created_at: datetime, window_seconds: int) -> int:
    return int(created_at.timestamp()) // window_seconds * window_seconds


@dataclass(frozen=True)
class WindowAggregate:
    event_type: str
    window_start: int
    count: int
    total_amount: float


@dataclass
class StreamProcessor:
    """Windowed count + amount aggregation keyed by event type."""

    window_seconds: int = 60

    def process(self, events: list[Event]) -> list[WindowAggregate]:
        buckets: dict[tuple[str, int], list[float]] = {}
        for event in events:
            start = _window_start(event.created_at, self.window_seconds)
            key = (event.type, start)
            amount = event.payload.get("amount", 0.0)
            buckets.setdefault(key, []).append(float(amount))  # type: ignore[arg-type]
        out: list[WindowAggregate] = []
        for (event_type, start), amounts in sorted(buckets.items()):
            out.append(
                WindowAggregate(
                    event_type=event_type,
                    window_start=start,
                    count=len(amounts),
                    total_amount=round(sum(amounts), 4),
                )
            )
        return out


def now() -> datetime:
    return datetime.now(UTC)
