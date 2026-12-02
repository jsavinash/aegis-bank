from typing import Any

from aegis.ai.registry import FEATURES, feature_index
from aegis.ai.router import registered_keys
from aegis.app import create_app
from fastapi.testclient import TestClient

c = TestClient(create_app())


def test_registry_has_all_46_features() -> None:
    assert len(FEATURES) == 46
    assert len(feature_index()) == 46


def test_every_feature_has_a_handler() -> None:
    keys = registered_keys()
    missing = [f.key for f in FEATURES if f.key not in keys]
    assert missing == []


def test_list_features_endpoint() -> None:
    r = c.get("/ai/features")
    assert r.status_code == 200
    assert len(r.json()) == 46


def test_dispatch_unknown_key_404() -> None:
    assert c.post("/ai/does_not_exist", json={"payload": {}}).status_code == 404


def _run(key: str, payload: dict[str, Any]) -> dict[str, Any]:
    r = c.post(f"/ai/{key}", json={"payload": payload})
    assert r.status_code == 200, r.text
    body: dict[str, Any] = r.json()
    return body


def test_service_domain() -> None:
    assert _run("contact_centre", {"text": "my card was lost"})["intent"] == "fraud"
    assert _run("account_card_servicing", {"action": "freeze"})["requires_approval"] is True
    assert _run("voice_banking", {"text": "pay a bill", "amount": 100})["kind"] == "billpay"


def test_fraud_domain() -> None:
    assert _run("realtime_fraud", {"velocity_1h": 10})["level"] in {
        "low",
        "medium",
        "high",
        "critical",
    }
    assert _run("aml_monitoring", {"structuring": 1.0})["verdict"] in {
        "approve",
        "step_up",
        "escalate",
    }
    inv = _run("aml_investigation", {"customer_id": "cust-1", "signals": {"structuring": 1.0}})
    assert inv["typology"] == "structuring"


def test_compliance_domain() -> None:
    assert _run("kyc_cdd", {"has_id": True, "has_ubo": True})["status"] == "verified"
    assert _run("sanctions_screening", {"name": "john bad"})["match"] is True
    gaps = _run("regulatory_change", {"obligation": "x", "controls": [{"ok": False}]})
    assert gaps["compliant"] is False


def test_lending_domain() -> None:
    assert _run("credit_underwriting", {"score": 0.9})["decision"] == "approve"
    assert _run("income_verification", {"document": "paystub.pdf"})["verified"] is True


def test_wealth_domain() -> None:
    assert _run("robo_rebalance", {"target": {"A": 0.5}, "current": {"A": 0.2}})["auto"] is True
    assert _run("tax_loss_harvesting", {"holdings": [{"unrealized": -5}]})["harvest"] is True


def test_payments_domain() -> None:
    assert (
        _run("payment_initiation", {"amount": 100, "mandate_limit": 500})["within_mandate"] is True
    )
    assert _run("reconciliation", {"records": [{"id": "a"}]})["resolved"] is False


def test_ops_domain() -> None:
    assert _run("cyber_triage", {"severity": 0.9})["contain"] is True
    assert _run("knowledge_search", {"query": "policy", "corpus": ["policy doc"]})["cited"] is True


def test_markets_domain() -> None:
    assert _run("enterprise_risk", {"score": 0.8})["approval_required"] is True
    assert _run("pitchbook", {"company": "Acme"})["generated"] is True
