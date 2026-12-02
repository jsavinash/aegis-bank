from mcp_aegis.features.tools import (
    aml_triage,
    approve_investigation,
    fraud_score,
    investigate_alert,
    kyc_transition,
)
from mcp_aegis.server import build_server


def test_fraud_score_low() -> None:
    r = fraud_score({})
    assert r["level"] == "low" and 0.0 <= r["value"] <= 1.0


def test_fraud_score_high_jurisdiction_raises() -> None:
    base = fraud_score({})["value"]
    raised = fraud_score({"high_risk_jurisdiction": True})["value"]
    assert raised > base


def test_aml_triage_escalates() -> None:
    r = aml_triage({"structuring": True, "high_risk_jurisdiction": True, "cash_intensity": 0.9})
    assert r["verdict"] == "escalate"


def test_kyc_transition_valid_and_invalid() -> None:
    assert kyc_transition("pending", "in_review")["ok"] is True
    bad = kyc_transition("verified", "rejected")
    assert bad["ok"] is False


def test_server_registers_tools() -> None:
    server = build_server()
    import asyncio

    tools = asyncio.run(server.list_tools())
    names = {t.name for t in tools}
    assert {
        "fraud_score",
        "aml_triage",
        "kyc_transition",
        "investigate_alert",
        "approve_investigation",
    } <= names


def test_investigate_alert_structuring() -> None:
    r = investigate_alert(
        {
            "customer_id": "c1",
            "amount": 9000,
            "signals": {"structuring": True, "cash_intensity": 0.9},
        }
    )
    assert r["typology"] == "structuring"
    assert r["requires_approval"] is True and r["status"] == "pending_review"


def test_approve_investigation_files() -> None:
    assert approve_investigation("run-1", True)["status"] == "filed"
    assert approve_investigation("run-1", False)["status"] == "pending_review"
