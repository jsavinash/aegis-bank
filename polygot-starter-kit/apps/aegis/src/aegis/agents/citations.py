"""Groundedness verifier: a hard gate, not a hope.

Every factual claim in a SAR narrative must carry a citation span that resolves to
an evidence item; ungrounded claims are rejected before the narrative reaches a
human or a filing (`06_ai_native_reference_architectures.md`, cross-cutting rule 4).
"""

from __future__ import annotations

from dataclasses import dataclass

from .state import EvidenceItem, Narrative


@dataclass(frozen=True)
class Verification:
    grounded: bool
    missing_refs: list[str]


class GroundednessVerifier:
    """Rejects narratives whose citations do not resolve to evidence."""

    def verify(self, narrative: Narrative, evidence: list[EvidenceItem]) -> Verification:
        known = {e.ref for e in evidence}
        missing = sorted({c.ref for c in narrative.citations if c.ref not in known})
        return Verification(grounded=not missing, missing_refs=missing)
