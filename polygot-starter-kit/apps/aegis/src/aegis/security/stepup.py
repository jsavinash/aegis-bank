"""Step-up authentication: require a fresh re-auth for high-consequence actions.

A dependency that accepts either a fresh grant (within TTL) or an explicit
``x-step-up: true`` header (BFF performed the challenge). Offline in-memory.
"""

from __future__ import annotations

import time
from dataclasses import dataclass, field

from fastapi import Depends, HTTPException, Request, status

from ..settings import settings
from .auth import Principal, require_principal


@dataclass
class StepUpStore:
    ttl_seconds: int = 300
    _granted: dict[str, float] = field(default_factory=dict)

    def grant(self, subject: str) -> None:
        self._granted[subject] = time.time()

    def is_fresh(self, subject: str) -> bool:
        last = self._granted.get(subject)
        return last is not None and (time.time() - last) <= self.ttl_seconds


_store = StepUpStore()


def require_step_up(request: Request, principal: Principal = Depends(require_principal)) -> None:  # noqa: B008
    """Dependency: require a fresh step-up (header or recent grant) else 428."""
    if settings.auth_mode != "enforce":
        return
    if request.headers.get("x-step-up") == "true":
        return
    if _store.is_fresh(principal.subject):
        return
    raise HTTPException(
        status_code=status.HTTP_428_PRECONDITION_REQUIRED, detail="step_up_required"
    )


def grant(subject: str) -> None:
    _store.grant(subject)


def reset() -> None:
    _store._granted.clear()
