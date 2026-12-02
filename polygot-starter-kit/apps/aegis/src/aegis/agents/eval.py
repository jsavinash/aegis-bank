"""Offline eval harness: tagged regression suite + calibrated judge + CI gate.

Stand-in for Ragas + Langfuse experiment model (`04_ai_stack_pillars.md`, Pillar 6).
The tagged suite (fact / multi-hop / temporal / unanswerable) is the deliverable that
runs in CI and blocks a merge when quality regresses. The judge is a deterministic,
calibrated rubric scorer (models are bad at absolute 1-10, good at "is A better than
B"); in production it is a pinned, bias-controlled LLM-as-judge.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from .graph import CaseGraph
from .state import CaseState


@dataclass(frozen=True)
class TaggedCase:
    """A single labelled eval case, tagged by question type."""

    name: str
    tags: tuple[str, ...]
    customer_id: str
    amount: float
    signals: dict[str, float]
    expected_typology: str
    expect_grounded: bool


SUITE: list[TaggedCase] = [
    TaggedCase(
        name="structuring_fact",
        tags=("fact",),
        customer_id="cust-1",
        amount=18600.0,
        signals={"structuring": 1.0, "cash_intensity": 0.9, "velocity_24h": 4.0},
        expected_typology="structuring",
        expect_grounded=True,
    ),
    TaggedCase(
        name="mule_network_multi_hop",
        tags=("multi-hop",),
        customer_id="cust-1",
        amount=9400.0,
        signals={"velocity_24h": 14.0},
        expected_typology="mule",
        expect_grounded=True,
    ),
    TaggedCase(
        name="trade_temporal",
        tags=("temporal",),
        customer_id="cust-2",
        amount=48000.0,
        signals={"high_risk_jurisdiction": 1.0},
        expected_typology="trade_based",
        expect_grounded=True,
    ),
    TaggedCase(
        name="unanswerable_no_signals",
        tags=("unanswerable",),
        customer_id="cust-unknown",
        amount=0.0,
        signals={},
        expected_typology="unknown",
        expect_grounded=False,
    ),
]


@dataclass(frozen=True)
class CaseScore:
    name: str
    tags: tuple[str, ...]
    score: float
    typology: str | None
    grounded: bool


@dataclass
class EvalReport:
    cases: list[CaseScore] = field(default_factory=list)

    @property
    def total(self) -> int:
        return len(self.cases)

    @property
    def mean_score(self) -> float:
        if not self.cases:
            return 0.0
        return round(sum(c.score for c in self.cases) / len(self.cases), 4)

    @property
    def failures(self) -> list[str]:
        return [c.name for c in self.cases if c.score < 1.0]


class Judge:
    """Calibrated rubric judge: typology correctness + groundedness."""

    def score(self, state: CaseState, case: TaggedCase) -> CaseScore:
        typology_ok = state.typology == case.expected_typology
        grounded = bool(state.narrative and state.narrative.citations)
        grounded_ok = grounded if case.expect_grounded else not grounded
        score = 0.6 * (1.0 if typology_ok else 0.0) + 0.4 * (1.0 if grounded_ok else 0.0)
        return CaseScore(
            name=case.name,
            tags=case.tags,
            score=round(score, 4),
            typology=state.typology,
            grounded=grounded,
        )


class EvalSuite:
    """Run the tagged suite through the graph and gate on mean score."""

    def __init__(self, suite: list[TaggedCase] | None = None) -> None:
        self.cases = list(suite if suite is not None else SUITE)
        self.judge = Judge()

    def run(self, graph: CaseGraph) -> EvalReport:
        report = EvalReport()
        for case in self.cases:
            state = CaseState(
                alert_id=f"eval-{case.name}",
                customer_id=case.customer_id,
                amount=case.amount,
                signals=dict(case.signals),
            )
            outcome = graph.run(state)
            report.cases.append(self.judge.score(outcome.state, case))
        return report

    @staticmethod
    def gate(report: EvalReport, min_mean: float = 0.95) -> bool:
        """CI gate: block the merge when the mean score regresses below ``min_mean``."""
        return report.mean_score >= min_mean
