from typing import Any

from aegis.agents.graph import CaseGraph
from aegis.agents.state import CaseState
from aegis.app import create_app
from fastapi.testclient import TestClient

c = TestClient(create_app())


def _start(**overrides: Any) -> Any:
    payload = {
        "alert_id": "alert-1",
        "customer_id": "cust-1",
        "amount": 18600.0,
        "signals": {"structuring": 1.0, "cash_intensity": 0.9},
    }
    payload.update(overrides)
    return c.post("/investigation/start", json=payload)


def test_investigation_start_pauses_for_approval() -> None:
    r = _start()
    body = r.json()
    assert r.status_code == 201
    assert body["typology"] == "structuring"
    assert body["status"] == "pending_review"
    assert body["requires_approval"] is True
    assert body["evidence_count"] > 0
    assert body["qa"] is not None


def test_investigation_approve_files_sar() -> None:
    _start(alert_id="alert-2")
    r = c.post("/investigation/alert-2/approve")
    body = r.json()
    assert r.status_code == 200
    assert body["status"] == "filed"
    assert body["approved"] is True


def test_investigation_get_missing_404() -> None:
    r = c.get("/investigation/does-not-exist")
    assert r.status_code == 404


def test_investigation_eval_gate_passes() -> None:
    r = c.post("/investigation/eval")
    body = r.json()
    assert r.status_code == 200
    assert body["gate_passed"] is True
    assert body["mean_score"] == 1.0
    assert body["failures"] == []


def test_graph_checkpoints_and_resume() -> None:
    graph = CaseGraph()
    state = CaseState(
        alert_id="alert-3",
        customer_id="cust-2",
        amount=48000.0,
        signals={"high_risk_jurisdiction": 1.0},
    )
    outcome = graph.run(state)
    assert outcome.outcome == "pending_review"
    assert len(graph.checkpoints("alert-3")) == 5

    outcome.state.approved = True
    resumed = graph.resume(outcome.state)
    assert resumed.outcome == "filed"
    assert resumed.state.status == "filed"


def test_resume_without_approval_stays_pending() -> None:
    graph = CaseGraph()
    state = CaseState(alert_id="alert-4", customer_id="cust-1", signals={"structuring": 1.0})
    outcome = graph.run(state)
    resumed = graph.resume(outcome.state)  # approved is False
    assert resumed.outcome == "pending_review"
