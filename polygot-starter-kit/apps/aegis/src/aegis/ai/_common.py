"""Shared helpers for the AI feature handlers (deterministic, offline-safe)."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

Handler = Callable[[dict[str, Any]], dict[str, Any]]


def clamp(x: float) -> float:
    """Clamp a value to the 0..1 range."""
    return max(0.0, min(1.0, x))


def band(value: float) -> str:
    """Map a 0..1 score to a risk band."""
    if value >= 0.85:
        return "critical"
    if value >= 0.65:
        return "high"
    if value >= 0.4:
        return "medium"
    return "low"


def num(payload: dict[str, Any], key: str, default: float = 0.0) -> float:
    """Read a float from a payload, tolerating bad input."""
    try:
        return float(payload.get(key, default))
    except (TypeError, ValueError):
        return default


def flag(payload: dict[str, Any], key: str) -> bool:
    """Read a boolean flag from a payload."""
    return bool(payload.get(key, False))


def weighted(signals: dict[str, Any], weights: dict[str, float]) -> float:
    """Weighted sum of clamped signals (a tiny deterministic scorer)."""
    total = 0.0
    for key, weight in weights.items():
        total += weight * clamp(num(signals, key))
    return clamp(total)


def breakdown(signals: dict[str, Any], weights: dict[str, float]) -> tuple[float, dict[str, float]]:
    """Return (clamped total, per-signal contribution) for explainable scoring."""
    contributions: dict[str, float] = {}
    total = 0.0
    for key, weight in weights.items():
        contribution = weight * clamp(num(signals, key))
        contributions[key] = round(contribution, 4)
        total += contribution
    return clamp(total), contributions


def top_reasons(contributions: dict[str, float], limit: int = 3) -> list[str]:
    """Return the highest-contributing signal names as human-readable reasons."""
    ordered = sorted(contributions.items(), key=lambda kv: -kv[1])
    return [k for k, v in ordered if v > 0][:limit]
