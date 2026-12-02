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
