"""The Aegis-IR case graph: a LangGraph-shaped supervisor + specialist pipeline.

Replaces the LangGraph ``StateGraph`` in production; here it is a deterministic
pure-Python state machine with a Postgres-checkpointer stand-in (in-memory
snapshots). Every super-step is checkpointed so a crashed run resumes where it
stopped; the run pauses at the HITL approval gate before any external action
(filing a SAR) via ``requires_approval`` (`06_ai_native_reference_architectures.md`).
"""

from __future__ import annotations

from dataclasses import dataclass

from ..strategies.model_router import ModelRouter
from .citations import GroundednessVerifier
from .fixtures import GRAPH_EDGES, TYPOLOGY_CORPUS
from .guardrails import GuardrailEngine
from .nodes import (
    EvidenceGatherer,
    NarrativeWriter,
    NetworkAnalyst,
    Node,
    QAReviewer,
    TypologyAnalyst,
)
from .retrieval import GraphStore, HybridRetriever, Router
from .state import CaseState


@dataclass(frozen=True)
class InvestigationOutcome:
    """The result of an investigation run (or resume)."""

    state: CaseState
    outcome: str  # "pending_review" | "filed"


class CaseGraph:
    """Supervisor + specialist graph with checkpointing and a HITL gate."""

    def __init__(self, qa_threshold: float = 0.85) -> None:
        self.guardrails = GuardrailEngine(fail_closed=True)
        self.router = ModelRouter()
        self.retriever = HybridRetriever(TYPOLOGY_CORPUS)
        self.graph = GraphStore()
        for src, dst, superseded in GRAPH_EDGES:
            self.graph.add_edge(src, dst, superseded)
        self.verifier = GroundednessVerifier()
        self._nodes: list[Node] = [
            EvidenceGatherer(self.guardrails),
            TypologyAnalyst(self.retriever, self.router),
            NetworkAnalyst(self.graph, Router()),
            NarrativeWriter(self.verifier, self.guardrails, self.router),
            QAReviewer(qa_threshold),
        ]
        self._checkpoints: dict[str, list[CaseState]] = {}

    def run(self, state: CaseState) -> InvestigationOutcome:
        """Execute the full graph, checkpointing after every node."""
        checkpoints: list[CaseState] = []
        for node in self._nodes:
            state = node.run(state)
            checkpoints.append(state.model_copy(deep=True))
            if not self.guardrails.check_input(state.customer_id).allowed:
                state.status = "blocked"
                break
        self._checkpoints[state.alert_id] = checkpoints
        state.status = "pending_review"
        state.requires_approval = True
        state.log("graph.paused reason=approval_gate")
        return InvestigationOutcome(state=state, outcome="pending_review")

    def resume(self, state: CaseState) -> InvestigationOutcome:
        """Resume a paused run after human approval and file the SAR."""
        call = self.guardrails.check_tool_call("file_sar", "narrative", {})
        if call.action == "require_approval" and not state.approved:
            state.log("resume.blocked reason=approval_required")
            return InvestigationOutcome(state=state, outcome="pending_review")
        if not call.allowed:
            state.log(f"resume.blocked rule={call.rule}")
            return InvestigationOutcome(state=state, outcome="pending_review")
        state.status = "filed"
        state.requires_approval = False
        state.log("graph.filed tool=file_sar idempotency_key=" + state.alert_id)
        return InvestigationOutcome(state=state, outcome="filed")

    def checkpoints(self, alert_id: str) -> list[CaseState]:
        """Return the checkpoint trail for a run (time-travel stand-in)."""
        return list(self._checkpoints.get(alert_id, []))
