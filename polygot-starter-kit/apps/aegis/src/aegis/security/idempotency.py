"""Idempotency support: reject duplicate POSTs by ``Idempotency-Key``.

A dependency that records keys per process; a repeated key on the same route is
rejected with 409 (prevents double-submit). Offline in-memory; production swaps a
shared store (Redis/Postgres).
"""

from __future__ import annotations

from dataclasses import dataclass, field

from fastapi import HTTPException, Request, status


@dataclass
class IdempotencyStore:
    """Process-local set of seen keys."""

    _seen: set[str] = field(default_factory=set)

    def record(self, key: str) -> bool:
        """Return True if new (and record it), False if already seen."""
        if key in self._seen:
            return False
        self._seen.add(key)
        return True


_store = IdempotencyStore()


def idempotent(request: Request) -> None:
    """Dependency: enforce idempotency when an ``Idempotency-Key`` is present."""
    key = request.headers.get("idempotency-key")
    if key and not _store.record(key):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail="duplicate idempotency key"
        )


def reset() -> None:
    """Clear the store (tests)."""
    _store._seen.clear()
