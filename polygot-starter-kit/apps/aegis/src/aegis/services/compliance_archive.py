"""Compliance case archive with retention / legal hold (persistence stand-in)."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import UTC, datetime
from uuid import UUID, uuid4


def _now() -> datetime:
    return datetime.now(UTC)


@dataclass
class ArchivedCase:
    id: UUID
    alert_id: str
    typology: str | None
    narrative: str
    legal_hold: bool = False
    created_at: datetime = field(default_factory=_now)


@dataclass
class ComplianceArchive:
    """Append-only archive of filed cases (swap for Postgres/WORM)."""

    _cases: dict[UUID, ArchivedCase] = field(default_factory=dict)

    def archive(
        self, alert_id: str, typology: str | None, narrative: str, legal_hold: bool = False
    ) -> ArchivedCase:
        case = ArchivedCase(
            id=uuid4(),
            alert_id=alert_id,
            typology=typology,
            narrative=narrative,
            legal_hold=legal_hold,
        )
        self._cases[case.id] = case
        return case

    def get(self, case_id: UUID) -> ArchivedCase | None:
        return self._cases.get(case_id)

    def list(self, legal_hold: bool | None = None) -> list[ArchivedCase]:
        cases = list(self._cases.values())
        if legal_hold is not None:
            cases = [c for c in cases if c.legal_hold == legal_hold]
        return cases

    def set_legal_hold(self, case_id: UUID, hold: bool) -> ArchivedCase:
        case = self._cases[case_id]
        case.legal_hold = hold
        return case
