"""Fraud, financial crime & AML handlers (monitoring + investigation)."""

from __future__ import annotations

from typing import Any

from ..agents.graph import CaseGraph
from ..agents.state import CaseState
from ._common import Handler, band, num, weighted

_FRAUD_WEIGHTS = {
    "velocity_1h": 0.2,
    "device_shared_count": 0.2,
    "device_age_days": 0.2,
    "merchant_risk": 0.2,
    "prior_chargebacks": 0.2,
}
_AML_WEIGHTS = {
    "velocity_24h": 0.25,
    "structuring": 0.25,
    "high_risk_jurisdiction": 0.25,
    "cash_intensity": 0.25,
}
_graph = CaseGraph()


def realtime_fraud(payload: dict[str, Any]) -> dict[str, Any]:
    score = weighted(payload, _FRAUD_WEIGHTS)
    return {"score": round(score, 4), "level": band(score)}


def fraud_alert_triage(payload: dict[str, Any]) -> dict[str, Any]:
    score = weighted(payload, _FRAUD_WEIGHTS)
    verdict = "decline" if score >= 0.85 else "step_up" if score >= 0.5 else "approve"
    return {"verdict": verdict, "rationale": f"score {score:.2f}", "confidence": 0.8}


def fraud_confirmation(payload: dict[str, Any]) -> dict[str, Any]:
    return {"step_up": True, "channel": "3ds", "escalate": num(payload, "risk") > 0.7}


def scam_interception(payload: dict[str, Any]) -> dict[str, Any]:
    payee_new = bool(payload.get("new_payee", False))
    risk = 0.7 if payee_new and num(payload, "amount") > 1000 else 0.2
    return {
        "hold": risk > 0.5,
        "risk": round(risk, 4),
        "reason": "new_payee" if payee_new else "known",
    }


def aml_monitoring(payload: dict[str, Any]) -> dict[str, Any]:
    score = weighted(payload, _AML_WEIGHTS)
    verdict = "escalate" if score >= 0.65 else "step_up" if score >= 0.4 else "approve"
    return {"score": round(score, 4), "level": band(score), "verdict": verdict}


def aml_investigation(payload: dict[str, Any]) -> dict[str, Any]:
    state = CaseState(
        alert_id=str(payload.get("alert_id", "inline")),
        customer_id=str(payload.get("customer_id", "")),
        amount=num(payload, "amount"),
        signals=dict(payload.get("signals", {})),
    )
    outcome = _graph.run(state)
    return {
        "typology": outcome.state.typology,
        "status": outcome.state.status,
        "requires_approval": outcome.state.requires_approval,
        "grounded": bool(outcome.state.narrative and outcome.state.narrative.citations),
    }


def sar_narrative(payload: dict[str, Any]) -> dict[str, Any]:
    typology = str(payload.get("typology", "unknown"))
    amount = num(payload, "amount")
    return {
        "narrative": f"Typology {typology}; aggregate {amount:.2f}.",
        "citations_required": True,
    }


HANDLERS: dict[str, Handler] = {
    "realtime_fraud": realtime_fraud,
    "fraud_alert_triage": fraud_alert_triage,
    "fraud_confirmation": fraud_confirmation,
    "scam_interception": scam_interception,
    "aml_monitoring": aml_monitoring,
    "aml_investigation": aml_investigation,
    "sar_narrative": sar_narrative,
}
