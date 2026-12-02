"""Compliance handlers: KYC/CDD, sanctions, reporting, Lexicon change mapping."""

from __future__ import annotations

from typing import Any

from ._common import Handler, flag

_SANCTIONS_LIST = {"john bad", "evil corp", "blocked person", "sanctioned entity"}
_PEP_LIST = {"politician", "minister", "mp"}


def kyc_cdd(payload: dict[str, Any]) -> dict[str, Any]:
    """Run customer due diligence and decide verification status."""
    has_id = flag(payload, "has_id")
    has_ubo = flag(payload, "has_ubo")
    has_aml = flag(payload, "has_aml")
    checks = {"id": has_id, "ubo": has_ubo, "aml": has_aml}
    if has_id and has_ubo:
        status = "verified"
    elif has_id or has_ubo:
        status = "in_review"
    else:
        status = "pending"
    missing = [k for k, ok in checks.items() if not ok]
    return {
        "status": status,
        "checks": checks,
        "missing": missing,
        "risk_rating": "high" if not has_aml else "standard",
        "approval_required": status == "verified",
    }


def sanctions_screening(payload: dict[str, Any]) -> dict[str, Any]:
    """Screen a name against sanctions and PEP lists."""
    name = str(payload.get("name", "")).lower().strip()
    sanctions = name in _SANCTIONS_LIST
    pep = name in _PEP_LIST
    return {
        "match": sanctions or pep,
        "sanctions_match": sanctions,
        "pep_match": pep,
        "list": "sanctions" if sanctions else "pep" if pep else "none",
        "action": "block" if sanctions else "enhanced_dd" if pep else "clear",
    }


def regulatory_reporting(payload: dict[str, Any]) -> dict[str, Any]:
    """Draft a regulatory return for a reporting period."""
    period = str(payload.get("period", "current"))
    template = str(payload.get("template", "standard"))
    return {
        "report": f"regulatory return for {period}",
        "template": template,
        "status": "drafted",
        "approval_required": True,
        "fields": ["entity", "period", "totals", "exceptions"],
    }


def regulatory_change(payload: dict[str, Any]) -> dict[str, Any]:
    """Lexicon pattern: map an obligation to controls and emit a gap register."""
    obligation = str(payload.get("obligation", ""))
    controls = list(payload.get("controls", []))
    mapped = []
    gaps = []
    for control in controls:
        name = str(control.get("name", "control"))
        if control.get("ok", False):
            mapped.append(name)
        else:
            gaps.append({"control": name, "severity": control.get("severity", "high")})
    return {
        "obligation": obligation,
        "mapped": mapped,
        "gaps": gaps,
        "compliant": not gaps,
        "approval_required": bool(gaps),
        "remediation": [f"update {g['control']}" for g in gaps],
    }


def disputes_chargeback(payload: dict[str, Any]) -> dict[str, Any]:
    """Decide a chargeback outcome from the available evidence."""
    evidence = flag(payload, "has_evidence")
    amount = payload.get("amount", 0.0)
    if evidence:
        outcome, reason = "favour_customer", "evidence_provided"
    else:
        outcome, reason = "escalate", "insufficient_evidence"
    return {
        "outcome": outcome,
        "reason": reason,
        "workflow": "chargeback",
        "amount": amount,
        "next_step": "notify_customer" if evidence else "request_evidence",
    }


def agentic_bi(payload: dict[str, Any]) -> dict[str, Any]:
    """Answer a governed business question with citations."""
    question = str(payload.get("question", ""))
    return {
        "answer": f"Governed answer for: {question}",
        "cited": True,
        "sources": ["warehouse", "metric catalog"],
        "confidence": 0.75,
    }


HANDLERS: dict[str, Handler] = {
    "kyc_cdd": kyc_cdd,
    "sanctions_screening": sanctions_screening,
    "regulatory_reporting": regulatory_reporting,
    "regulatory_change": regulatory_change,
    "disputes_chargeback": disputes_chargeback,
    "agentic_bi": agentic_bi,
}
