"""In-memory run store: the durable-execution stand-in.

Production uses Temporal (crash-proof, days-long HITL waits, idempotent side
effects). Here runs live in a process-local dict keyed by alert id so the API and
tests can create, inspect and resume investigations without external services.
"""

from __future__ import annotations

from .state import CaseState


class InvestigationStore:
    """Keep the latest state per investigation, keyed by alert id."""

    def __init__(self) -> None:
        self._runs: dict[str, CaseState] = {}

    def save(self, state: CaseState) -> None:
        self._runs[state.alert_id] = state

    def get(self, alert_id: str) -> CaseState | None:
        return self._runs.get(alert_id)

    def list(self) -> list[CaseState]:
        return list(self._runs.values())

    def clear(self) -> None:
        self._runs.clear()
