"""Typed case state for the Aegis-IR agentic investigation.

Mirrors the `CaseState` LangGraph state schema in
`03_high_level_design_hld/06_ai_native_reference_architectures.md` (Project A).
The graph is LangGraph-shaped pure Python so it runs offline; in production each
node is a `StateGraph` node with a Postgres checkpointer and this model is the
typed shared state.
"""

from __future__ import annotations

from pydantic import BaseModel, Field


class EvidenceItem(BaseModel):
    """A single cited fact pulled from a system of record."""

    source: str
    kind: str
    ref: str
    snippet: str
    tenant: str = "default"
    in_force_from: str | None = None
    superseded_on: str | None = None


class Hypothesis(BaseModel):
    """A typology hypothesis with confidence and decisive evidence refs."""

    typology: str
    confidence: float
    rationale: str
    decisive_refs: list[str] = Field(default_factory=list)


class Citation(BaseModel):
    """A claim-to-evidence span; the groundedness verifier checks every ref."""

    claim: str
    ref: str


class Narrative(BaseModel):
    """A SAR narrative plus the citations that ground each factual claim."""

    text: str
    citations: list[Citation] = Field(default_factory=list)


class QAReview(BaseModel):
    """Policy/QA reviewer verdict on narrative defensibility."""

    confidence: float
    defensible: bool
    notes: str = ""


class CaseState(BaseModel):
    """The typed shared state that flows through every agent node."""

    alert_id: str
    customer_id: str
    amount: float = 0.0
    currency: str = "USD"
    signals: dict[str, float] = Field(default_factory=dict)
    typology: str | None = None
    evidence: list[EvidenceItem] = Field(default_factory=list)
    hypotheses: list[Hypothesis] = Field(default_factory=list)
    network: dict[str, object] = Field(default_factory=dict)
    narrative: Narrative | None = None
    qa: QAReview | None = None
    status: str = "open"
    requires_approval: bool = False
    approved: bool = False
    audit: list[str] = Field(default_factory=list)

    def log(self, message: str) -> None:
        """Append a step to the immutable audit trail."""
        self.audit.append(message)
