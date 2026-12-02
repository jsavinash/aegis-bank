from aegis.agents.eval import EvalSuite, Judge, TaggedCase
from aegis.agents.graph import CaseGraph
from aegis.agents.state import CaseState, Citation, Narrative


def test_eval_suite_all_pass() -> None:
    report = EvalSuite().run(CaseGraph())
    assert report.total == 4
    assert report.mean_score == 1.0
    assert report.failures == []
    assert EvalSuite.gate(report) is True


def test_judge_unanswerable_prefers_no_citations() -> None:
    judge = Judge()
    case = TaggedCase(
        name="u",
        tags=("unanswerable",),
        customer_id="x",
        amount=0.0,
        signals={},
        expected_typology="unknown",
        expect_grounded=False,
    )
    grounded_state = CaseState(alert_id="a", customer_id="x")
    grounded_state.typology = "unknown"
    grounded_state.narrative = _narrative(with_citation=True)
    assert judge.score(grounded_state, case).score < 1.0


def _narrative(with_citation: bool) -> Narrative:
    cites = [Citation(claim="c", ref="r")] if with_citation else []
    return Narrative(text="t", citations=cites)
