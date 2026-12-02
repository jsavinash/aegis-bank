"""Lexicon (reference architecture C): regulatory change intelligence.

A temporal obligation/control knowledge graph. Obligations and controls carry
validity intervals; ``gaps(as_of)`` returns controls that are not OK for an
obligation in force at a point in time. Superseded obligations are never promoted.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from ._common import Handler


@dataclass(frozen=True)
class Obligation:
    id: str
    text: str
    in_force_from: str
    superseded_on: str | None = None


@dataclass(frozen=True)
class Control:
    id: str
    obligation_id: str
    ok: bool
    evidence: str = ""


@dataclass
class LexiconKG:
    obligations: list[Obligation] = field(default_factory=list)
    controls: list[Control] = field(default_factory=list)

    def add_obligation(self, obligation: Obligation) -> None:
        self.obligations.append(obligation)

    def add_control(self, control: Control) -> None:
        self.controls.append(control)

    def _in_force(self, obligation: Obligation, as_of: str) -> bool:
        if obligation.in_force_from > as_of:
            return False
        return obligation.superseded_on is None or obligation.superseded_on > as_of

    def gaps(self, as_of: str) -> list[dict[str, object]]:
        """Return not-OK controls for obligations in force at ``as_of``."""
        active = {o.id for o in self.obligations if self._in_force(o, as_of)}
        return [
            {"control": c.id, "obligation": c.obligation_id, "evidence": c.evidence}
            for c in self.controls
            if c.obligation_id in active and not c.ok
        ]

    def map(self, obligation_id: str, as_of: str) -> dict[str, object]:
        obligation = next((o for o in self.obligations if o.id == obligation_id), None)
        if obligation is None or not self._in_force(obligation, as_of):
            return {"obligation": obligation_id, "in_force": False, "gaps": []}
        gaps = [g for g in self.gaps(as_of) if g["obligation"] == obligation_id]
        return {
            "obligation": obligation_id,
            "in_force": True,
            "mapped": [c.id for c in self.controls if c.obligation_id == obligation_id],
            "gaps": gaps,
            "compliant": not gaps,
        }


def handle(payload: dict[str, Any]) -> dict[str, Any]:
    """Map an obligation to controls and emit a gap register as-of a date."""
    kg = LexiconKG()
    for raw in payload.get("obligations", []):
        kg.add_obligation(
            Obligation(
                id=str(raw.get("id", "")),
                text=str(raw.get("text", "")),
                in_force_from=str(raw.get("in_force_from", "")),
                superseded_on=raw.get("superseded_on"),
            )
        )
    for raw in payload.get("controls", []):
        kg.add_control(
            Control(
                id=str(raw.get("id", "")),
                obligation_id=str(raw.get("obligation_id", "")),
                ok=bool(raw.get("ok", False)),
                evidence=str(raw.get("evidence", "")),
            )
        )
    as_of = str(payload.get("as_of", ""))
    obligation_id = str(payload.get("obligation_id", ""))
    result: dict[str, object] = {}
    if obligation_id:
        result = kg.map(obligation_id, as_of)
    else:
        result["gaps"] = kg.gaps(as_of)
    result["approval_required"] = bool(result.get("gaps"))
    return result


HANDLERS: dict[str, Handler] = {"lexicon_map": handle}
