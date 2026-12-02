from aegis.ai.ragas import (
    EvalCase,
    OnlineEval,
    RagasEvaluator,
    answer_relevancy,
    context_precision,
    context_recall,
    faithfulness,
)
from aegis.app import create_app
from fastapi.testclient import TestClient

c = TestClient(create_app())


def _perfect() -> EvalCase:
    return EvalCase(
        id="q1",
        question="mule network",
        answer="mule network",
        contexts=["mule network funds"],
        ground_truth="mule network",
        tags=("fact",),
    )


def test_metric_helpers() -> None:
    assert faithfulness("mule network", ["mule network"]) == 1.0
    assert answer_relevancy("mule network", "mule network") == 1.0
    assert context_precision(["mule network"], "mule network") == 1.0
    assert context_recall(["mule network"], "mule network") == 1.0


def test_evaluator_perfect_case() -> None:
    report = RagasEvaluator([_perfect()]).evaluate()
    assert report == {
        "faithfulness": 1.0,
        "answer_relevancy": 1.0,
        "context_precision": 1.0,
        "context_recall": 1.0,
    }


def test_online_eval() -> None:
    online = OnlineEval()
    online.log(_perfect())
    assert online.metrics()["faithfulness"] == 1.0


def test_ragas_endpoints() -> None:
    case = {
        "id": "q2",
        "question": "mule network",
        "answer": "mule network",
        "contexts": ["mule network"],
        "ground_truth": "mule network",
    }
    r = c.post("/ops/ragas/evaluate", json={"cases": [case]})
    assert r.status_code == 200 and r.json()["faithfulness"] == 1.0
    assert c.post("/ops/ragas/online", json=case).status_code == 200
    assert "faithfulness" in c.get("/ops/ragas/online").json()
