from aegis.app import create_app
from fastapi.testclient import TestClient

c = TestClient(create_app())


def test_slo_tracking() -> None:
    c.post("/ops/slo/record", json={"ok": True, "latency_ms": 100.0})
    c.post("/ops/slo/record", json={"ok": False, "latency_ms": 500.0})
    body = c.get("/ops/slo").json()
    assert 0.0 <= body["availability"] <= 1.0
    assert body["latency_p95_ms"] > 0
    assert isinstance(body["compliant"], bool)


def test_cost_chargeback() -> None:
    c.post("/ops/cost/charge", json={"tenant": "t1", "tokens": 100})
    report = c.get("/ops/cost").json()
    assert report["t1"] == 100.0


def test_compliance_archive_and_legal_hold() -> None:
    created = c.post(
        "/ops/compliance/cases",
        json={"alert_id": "a-1", "typology": "structuring", "narrative": "n"},
    )
    case_id = created.json()["id"]
    assert created.status_code == 201

    c.post(f"/ops/compliance/cases/{case_id}/legal-hold", json={"hold": True})
    held = c.get("/ops/compliance/cases?legal_hold=true").json()
    assert any(case["id"] == case_id for case in held)

    assert (
        c.post(
            "/ops/compliance/cases/00000000-0000-0000-0000-00000000dead/legal-hold",
            json={"hold": True},
        ).status_code
        == 404
    )


def test_drift_endpoints() -> None:
    c.post("/ops/drift/fit", json={"data": [{"x": 0.0}, {"x": 0.1}]})
    r = c.post("/ops/drift/check", json={"data": [{"x": 1.0}, {"x": 1.0}]})
    assert r.status_code == 200 and r.json()["drift"] > 0.5


def test_champion_endpoints() -> None:
    shadow = c.post("/ops/champion/shadow", json={"features": {"velocity_1h": 1.0}})
    assert shadow.status_code == 200 and "champion" in shadow.json()
