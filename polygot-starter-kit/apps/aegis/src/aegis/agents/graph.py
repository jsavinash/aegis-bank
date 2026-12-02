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
from .audit import AuditEvent, AuditSink, InMemoryAuditSink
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

    def __init__(self, qa_threshold: float = 0.85, audit: AuditSink | None = None) -> None:
        self.guardrails = GuardrailEngine(fail_closed=True)
        self.router = ModelRouter()
        self.retriever = HybridRetriever(TYPOLOGY_CORPUS)
        self.graph = GraphStore()
        for src, dst, superseded in GRAPH_EDGES:
            self.graph.add_edge(src, dst, superseded)
        self.verifier = GroundednessVerifier()
        self.audit = audit or InMemoryAuditSink()
        self._nodes: list[Node] = [
            EvidenceGatherer(self.guardrails),
            TypologyAnalyst(self.retriever, self.router),
            NetworkAnalyst(self.graph, Router()),
            NarrativeWriter(self.verifier, self.guardrails, self.router),
            QAReviewer(qa_threshold),
        ]
        self._checkpoints: dict[str, list[CaseState]] = {}

    @property
    def nodes(self) -> tuple[Node, ...]:
        """The ordered specialist nodes (used by the durable runner)."""
        return tuple(self._nodes)

    def record_node(self, state: CaseState, node: Node) -> None:
        """Append an audit event for a completed node step."""
        self.audit.append(
            AuditEvent(
                action=f"node.{type(node).__name__}",
                resource=state.alert_id,
                metadata={"status": state.status},
            )
        )

    def finish(self, state: CaseState) -> InvestigationOutcome:
        """Finalize a run at the HITL approval gate (status + audit)."""
        state.status = "pending_review"
        state.requires_approval = True
        state.log("graph.paused reason=approval_gate")
        self.audit.append(
            AuditEvent(
                action="graph.paused", resource=state.alert_id, metadata={"reason": "approval_gate"}
            )
        )
        return InvestigationOutcome(state=state, outcome="pending_review")

    def run(self, state: CaseState) -> InvestigationOutcome:
        """Execute the full graph, checkpointing after every node."""
        checkpoints: list[CaseState] = []
        for node in self._nodes:
            state = node.run(state)
            checkpoints.append(state.model_copy(deep=True))
            self.record_node(state, node)
            if not self.guardrails.check_input(state.customer_id).allowed:
                state.status = "blocked"
                break
        self._checkpoints[state.alert_id] = checkpoints
        return self.finish(state)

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
        self.audit.append(
            AuditEvent(
                action="graph.filed",
                resource=state.alert_id,
                actor=state.approved and "supervisor" or "system",
                metadata={"tool": "file_sar", "idempotency_key": state.alert_id},
            )
        )
        return InvestigationOutcome(state=state, outcome="filed")

    def checkpoints(self, alert_id: str) -> list[CaseState]:
        """Return the checkpoint trail for a run (time-travel stand-in)."""
        return list(self._checkpoints.get(alert_id, []))

    def to_state_graph(self, checkpointer: object = None) -> object:
        """Compile this graph into a LangGraph-style ``StateGraph`` runtime."""
        from .graph_runtime import StateGraph

        builder = StateGraph()
        for index, node in enumerate(self._nodes):
            builder.add_node(f"step{index}", node.run)
            if index > 0:
                builder.add_edge(f"step{index - 1}", f"step{index}")

        def _finalize(state: CaseState) -> CaseState:
            state.status = "pending_review"
            state.requires_approval = True
            state.log("graph.paused reason=approval_gate")
            return state

        last = f"step{len(self._nodes) - 1}"
        builder.add_node("finalize", _finalize)
        builder.add_edge(last, "finalize")
        builder.set_entry("step0")
        return builder.compile(
            checkpointer=checkpointer,  # type: ignore[arg-type]
            dump=lambda state: state.model_dump(),
            load=lambda data: CaseState.model_validate(data),
        )
