"""Fraud, financial crime & AML handlers (detailed monitoring + investigation)."""

from __future__ import annotations

from typing import Any

from ..agents.graph import CaseGraph
from ..agents.state import CaseState
from ._common import Handler, band, breakdown, num, top_reasons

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
    """Score a transaction for fraud on the hot path (no LLM)."""
    score, parts = breakdown(payload, _FRAUD_WEIGHTS)
    if payload.get("high_risk_jurisdiction"):
        score = min(1.0, score + 0.15)
        parts["high_risk_jurisdiction"] = 0.15
    return {
        "score": round(score, 4),
        "level": band(score),
        "reasons": top_reasons(parts),
        "contributions": parts,
        "model": "gnn/gbm (stand-in: rules)",
        "latency_budget_ms": 150,
    }


def fraud_alert_triage(payload: dict[str, Any]) -> dict[str, Any]:
    """Triage a fraud alert into approve / step_up / decline with rationale."""
    score, parts = breakdown(payload, _FRAUD_WEIGHTS)
    if score >= 0.85:
        verdict, action = "decline", "block_and_notify"
    elif score >= 0.5:
        verdict, action = "step_up", "challenge_cardholder"
    else:
        verdict, action = "approve", "release"
    return {
        "verdict": verdict,
        "recommended_action": action,
        "rationale": f"score {score:.2f} from {top_reasons(parts)}",
        "confidence": 0.8,
        "score": round(score, 4),
    }


def fraud_confirmation(payload: dict[str, Any]) -> dict[str, Any]:
    """Decide whether and how to challenge the cardholder."""
    risk = num(payload, "risk")
    channel = "3ds" if num(payload, "amount") < 5000 else "biometric"
    return {
        "step_up": True,
        "channel": channel,
        "escalate": risk > 0.7,
        "reason": "high_risk" if risk > 0.7 else "routine",
        "fallback": "decline" if risk > 0.9 else "analyst_queue",
    }


def scam_interception(payload: dict[str, Any]) -> dict[str, Any]:
    """Hold a payment that looks like a scam (new payee + size)."""
    new_payee = bool(payload.get("new_payee", False))
    amount = num(payload, "amount")
    risk = 0.7 if new_payee and amount > 1000 else 0.2
    return {
        "hold": risk > 0.5,
        "risk": round(risk, 4),
        "level": band(risk),
        "reason": "new_payee" if new_payee else "known_payee",
        "customer_notified": risk > 0.5,
    }


def aml_monitoring(payload: dict[str, Any]) -> dict[str, Any]:
    """Score and triage a transaction for money laundering."""
    score, parts = breakdown(payload, _AML_WEIGHTS)
    verdict = "escalate" if score >= 0.65 else "step_up" if score >= 0.4 else "approve"
    return {
        "score": round(score, 4),
        "level": band(score),
        "verdict": verdict,
        "reasons": top_reasons(parts),
        "contributions": parts,
        "typologies": ["structuring"] if payload.get("structuring") else [],
    }


def aml_investigation(payload: dict[str, Any]) -> dict[str, Any]:
    """Run the full Aegis-IR detective squad and return a case summary."""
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
        "evidence_count": len(outcome.state.evidence),
        "qa_confidence": None if outcome.state.qa is None else outcome.state.qa.confidence,
        "audit_steps": len(outcome.state.audit),
    }


def sar_narrative(payload: dict[str, Any]) -> dict[str, Any]:
    """Draft a SAR narrative with explicit citation requirements."""
    typology = str(payload.get("typology", "unknown"))
    amount = num(payload, "amount")
    customer = str(payload.get("customer_id", "unknown"))
    text = (
        f"Customer {customer} exhibits {typology} behaviour; aggregate amount "
        f"{amount:.2f} {payload.get('currency', 'USD')}."
    )
    return {
        "narrative": text,
        "citations_required": True,
        "citations": [payload.get("evidence_ref", "evidence bundle")],
        "approval_required": True,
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
