"""Specialist agent nodes for the Aegis-IR investigation graph.

Each node is a deterministic, offline-safe stand-in for a production LangGraph node.
Nodes mutate and return the typed ``CaseState`` (LangGraph-shaped partial update),
append to the audit trail, and pass every tool call through the guardrail engine.
"""

from __future__ import annotations

from typing import Protocol

from ..strategies.model_router import ModelRouter
from .citations import GroundednessVerifier
from .fixtures import evidence_for
from .guardrails import GuardrailEngine
from .retrieval import GraphStore, HybridRetriever, Router
from .state import CaseState, Citation, EvidenceItem, Hypothesis, Narrative, QAReview

_EVIDENCE_TOOLS = ("get_transactions", "get_kyc", "screen_watchlist")


class Node(Protocol):
    """A graph node: a typed unit that transforms the shared case state."""

    def run(self, state: CaseState) -> CaseState: ...


class EvidenceGatherer:
    """Collect evidence across systems of record via guarded MCP-style tools."""

    def __init__(self, guardrails: GuardrailEngine) -> None:
        self.guardrails = guardrails

    def run(self, state: CaseState) -> CaseState:
        decision = self.guardrails.check_input(state.customer_id)
        if not decision.allowed:
            state.log(f"evidence.blocked rule={decision.rule}")
            return state
        gathered: list[EvidenceItem] = []
        for tool in _EVIDENCE_TOOLS:
            call = self.guardrails.check_tool_call(tool, "evidence", {})
            if not call.allowed:
                state.log(f"evidence.tool_blocked tool={tool} rule={call.rule}")
                continue
            gathered.extend(evidence_for(state.customer_id))
        state.evidence = gathered
        state.log(f"evidence.gathered count={len(gathered)}")
        return state


class TypologyAnalyst:
    """Identify the most likely typology via hybrid retrieval + signal scoring."""

    def __init__(self, retriever: HybridRetriever, router: ModelRouter) -> None:
        self.retriever = retriever
        self.router = router

    def run(self, state: CaseState) -> CaseState:
        route = self.router.for_step("reason")
        state.log(f"typology.route tier={route.tier} hosted={route.hosted}")
        query = " ".join(
            [
                "structuring" if state.signals.get("structuring", 0.0) else "",
                "mule network" if state.signals.get("velocity_24h", 0.0) > 10 else "",
                "trade based" if state.signals.get("high_risk_jurisdiction", 0.0) else "",
            ]
        )
        hits = self.retriever.search(query, k=2)
        refs = [e.ref for e in state.evidence[:2]]
        confidence = self._confidence(state)
        typology = self._pick(state)
        state.typology = typology
        state.hypotheses = [
            Hypothesis(
                typology=typology,
                confidence=confidence,
                rationale=f"signals indicate {typology}; retrieved {len(hits)} typologies",
                decisive_refs=refs,
            )
        ]
        state.log(f"typology.hypothesis typology={typology} confidence={confidence:.2f}")
        return state

    @staticmethod
    def _pick(state: CaseState) -> str:
        if state.signals.get("structuring", 0.0):
            return "structuring"
        if state.signals.get("high_risk_jurisdiction", 0.0):
            return "trade_based"
        if state.signals.get("velocity_24h", 0.0) > 10.0:
            return "mule"
        return "unknown"

    @staticmethod
    def _confidence(state: CaseState) -> float:
        raw = 0.0
        raw += 0.4 * (1.0 if state.signals.get("structuring", 0.0) else 0.0)
        raw += 0.3 * (1.0 if state.signals.get("high_risk_jurisdiction", 0.0) else 0.0)
        raw += 0.3 * min(1.0, state.signals.get("cash_intensity", 0.0))
        return round(min(1.0, raw), 4)


class NetworkAnalyst:
    """Map the entity neighbourhood, respecting temporal (superseded) edges."""

    def __init__(self, graph: GraphStore, router: Router) -> None:
        self.graph = graph
        self.router = router

    def run(self, state: CaseState) -> CaseState:
        question = f"{state.typology or ''} network connected mule ring"
        if not self.router.should_use_graph(question):
            state.log("network.skipped reason=lookup")
            return state
        neighbours = self.graph.neighbourhood(state.customer_id, hops=2, as_of="2026-12-02")
        state.network = {"entity": state.customer_id, "neighbours": neighbours}
        state.log(f"network.mapped neighbours={neighbours}")
        return state


class NarrativeWriter:
    """Draft a citation-required SAR narrative using two-pass structured output."""

    def __init__(
        self, verifier: GroundednessVerifier, guardrails: GuardrailEngine, router: ModelRouter
    ) -> None:
        self.verifier = verifier
        self.guardrails = guardrails
        self.router = router

    def run(self, state: CaseState) -> CaseState:
        route = self.router.for_step("narrate")
        state.log(f"narrative.pass1 tools=on tier={route.tier}")
        state.log("narrative.pass2 tools=off schema=on")
        typology = state.typology or "unknown"
        amount = state.amount
        text = (
            f"Alert {state.alert_id}: customer {state.customer_id} exhibits {typology} "
            f"behaviour with aggregate amount {amount:.2f} {state.currency}."
        )
        citations = [
            Citation(claim=f"{typology} indicator", ref=h.ref) for h in (self._top_hits(state))
        ]
        narrative = Narrative(text=text, citations=citations)
        verification = self.verifier.verify(narrative, state.evidence)
        output = self.guardrails.check_output(text)
        if not output.allowed:
            state.log(f"narrative.blocked rule={output.rule}")
            return state
        if not verification.grounded:
            state.log(f"narrative.ungrounded missing={verification.missing_refs}")
            narrative = Narrative(text=text, citations=[])
        state.narrative = narrative
        state.log(f"narrative.drafted grounded={verification.grounded}")
        return state

    @staticmethod
    def _top_hits(state: CaseState) -> list[EvidenceItem]:
        refs = set()
        for h in state.hypotheses:
            refs.update(h.decisive_refs)
        return [e for e in state.evidence if e.ref in refs]


class QAReviewer:
    """Score narrative defensibility; below threshold requires human review."""

    def __init__(self, threshold: float = 0.85) -> None:
        self.threshold = threshold

    def run(self, state: CaseState) -> CaseState:
        grounded = bool(state.narrative and state.narrative.citations)
        base = state.hypotheses[0].confidence if state.hypotheses else 0.0
        confidence = round(0.6 * base + (0.4 if grounded else 0.0), 4)
        defensible = confidence >= self.threshold
        state.qa = QAReview(
            confidence=confidence,
            defensible=defensible,
            notes="grounded" if grounded else "no grounded citations",
        )
        state.requires_approval = True  # filing a SAR is a write action
        state.log(f"qa.review confidence={confidence:.2f} defensible={defensible}")
        return state
