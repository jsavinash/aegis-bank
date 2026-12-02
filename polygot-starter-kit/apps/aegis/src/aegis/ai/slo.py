"""SLO tracking + cost chargeback (Pillar 6 / FinOps)."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class SloTracker:
    """Record request outcomes and compute availability / latency SLOs."""

    target_availability: float = 0.9995
    target_latency_ms: float = 150.0
    _results: list[tuple[bool, float]] = field(default_factory=list)

    def record(self, ok: bool, latency_ms: float) -> None:
        self._results.append((ok, latency_ms))

    def availability(self) -> float:
        if not self._results:
            return 1.0
        return round(sum(1 for ok, _ in self._results if ok) / len(self._results), 4)

    def latency_p95(self) -> float:
        if not self._results:
            return 0.0
        ordered = sorted(latency for _, latency in self._results)
        index = min(len(ordered) - 1, int(0.95 * len(ordered)))
        return round(ordered[index], 2)

    def compliant(self) -> bool:
        return (
            self.availability() >= self.target_availability
            and self.latency_p95() <= self.target_latency_ms
        )


@dataclass
class CostAccount:
    """Per-tenant token chargeback."""

    _by_tenant: dict[str, float] = field(default_factory=dict)

    def charge(self, tenant: str, tokens: int) -> None:
        self._by_tenant[tenant] = self._by_tenant.get(tenant, 0.0) + float(tokens)

    def report(self) -> dict[str, float]:
        return dict(self._by_tenant)
