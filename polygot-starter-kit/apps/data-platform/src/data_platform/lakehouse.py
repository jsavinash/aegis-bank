"""Lakehouse (Iceberg-style) + OLAP (ClickHouse-style), offline & deterministic.

``IcebergTable`` keeps append-only snapshots with time travel; ``OlapEngine``
answers group-by aggregations. Production swaps S3/Iceberg and ClickHouse; the
interface is unchanged.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import UTC, datetime


def _now() -> datetime:
    return datetime.now(UTC)


@dataclass(frozen=True)
class Snapshot:
    id: int
    created_at: datetime
    row_count: int


@dataclass
class IcebergTable:
    """Append-only table with snapshots and time travel."""

    name: str
    clock: Callable[[], datetime] = _now
    _snapshots: list[list[dict[str, object]]] = field(default_factory=lambda: [[]])
    _times: list[datetime] = field(default_factory=list)

    def __post_init__(self) -> None:
        if not self._times:
            self._times = [self.clock()]

    def append(self, records: list[dict[str, object]]) -> None:
        self._snapshots.append(self._snapshots[-1] + records)
        self._times.append(self.clock())

    def latest(self) -> list[dict[str, object]]:
        return list(self._snapshots[-1])

    def snapshot(self, snapshot_id: int) -> list[dict[str, object]]:
        return list(self._snapshots[snapshot_id])

    def snapshots(self) -> list[Snapshot]:
        return [
            Snapshot(id=i, created_at=self._times[i], row_count=len(rows))
            for i, rows in enumerate(self._snapshots)
        ]

    def time_travel(self, at: datetime) -> list[dict[str, object]]:
        """Rows as of ``at`` (latest snapshot at or before)."""
        chosen = 0
        for i, created in enumerate(self._times):
            if created <= at:
                chosen = i
        return list(self._snapshots[chosen])


@dataclass
class OlapEngine:
    """Group-by aggregation (ClickHouse-style)."""

    def query(
        self,
        records: list[dict[str, object]],
        group_by: list[str],
        agg: str,
        field_name: str,
    ) -> list[dict[str, object]]:
        buckets: dict[tuple[object, ...], list[float]] = {}
        for row in records:
            key = tuple(row.get(name) for name in group_by)
            value = row.get(field_name, 0.0)
            buckets.setdefault(key, []).append(float(value))  # type: ignore[arg-type]
        out: list[dict[str, object]] = []
        for key, values in sorted(buckets.items(), key=lambda kv: str(kv[0])):
            if agg == "count":
                result: float = float(len(values))
            elif agg == "sum":
                result = round(sum(values), 4)
            elif agg == "avg":
                result = round(sum(values) / len(values), 4) if values else 0.0
            else:
                raise ValueError(f"unsupported agg: {agg}")
            row_out: dict[str, object] = dict(zip(group_by, key, strict=False))
            row_out[agg] = result
            out.append(row_out)
        return out
