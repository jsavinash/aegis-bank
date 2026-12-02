from aegis.agents.supervisor import build_supervisor
from aegis.app import create_app
from fastapi.testclient import TestClient

c = TestClient(create_app())


def test_plan_fraud_includes_writer() -> None:
    sup = build_supervisor()
    assert sup.plan("detect fraud risk") == ["research", "analyst", "writer"]


def test_plan_regulation_skips_writer() -> None:
    sup = build_supervisor()
    assert sup.plan("map regulatory controls") == ["research", "analyst"]


def test_run_aggregates_results() -> None:
    sup = build_supervisor()
    out = sup.run("fraud risk", {"score": 0.9})
    assert out["plan"] == ["research", "analyst", "writer"]
    names = [r["agent"] for r in out["results"]]
    assert names == ["research", "analyst", "writer"]
    assert any(r["output"].get("score") == 0.9 for r in out["results"])


def test_supervisor_api() -> None:
    assert "research" in c.get("/supervisor/agents").json()["agents"]
    r = c.post("/supervisor/run", json={"goal": "aml investigation", "task": {"score": 0.7}})
    assert r.status_code == 200
    assert len(r.json()["results"]) == 3
