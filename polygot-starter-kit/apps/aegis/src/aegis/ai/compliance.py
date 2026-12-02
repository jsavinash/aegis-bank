"""Compliance handlers: KYC/CDD, sanctions, reporting, Lexicon change mapping."""

from __future__ import annotations

from typing import Any

from ._common import Handler, flag

_SANCTIONS_LIST = {"john bad", "evil corp", "blocked person"}


def kyc_cdd(payload: dict[str, Any]) -> dict[str, Any]:
    has_id = flag(payload, "has_id")
    has_ubo = flag(payload, "has_ubo")
    status = "verified" if has_id and has_ubo else "in_review"
    return {"status": status, "checks": {"id": has_id, "ubo": has_ubo}}


def sanctions_screening(payload: dict[str, Any]) -> dict[str, Any]:
    name = str(payload.get("name", "")).lower()
    match = name in _SANCTIONS_LIST
    return {"match": match, "list": "open sanctions" if match else "none"}


def regulatory_reporting(payload: dict[str, Any]) -> dict[str, Any]:
    period = str(payload.get("period", "current"))
    return {
        "report": f"regulatory return for {period}",
        "status": "drafted",
        "approval_required": True,
    }


def regulatory_change(payload: dict[str, Any]) -> dict[str, Any]:
    """Lexicon pattern: map an obligation to internal controls, emit gaps."""
    obligation = str(payload.get("obligation", ""))
    controls = list(payload.get("controls", []))
    gaps = [c for c in controls if not flag({"ok": c.get("ok", False)}, "ok")]
    return {
        "obligation": obligation,
        "mapped": len(controls),
        "gaps": gaps,
        "compliant": not gaps,
        "approval_required": bool(gaps),
    }


def disputes_chargeback(payload: dict[str, Any]) -> dict[str, Any]:
    evidence = flag(payload, "has_evidence")
    outcome = "favour_customer" if evidence else "escalate"
    return {"outcome": outcome, "workflow": "chargeback"}


def agentic_bi(payload: dict[str, Any]) -> dict[str, Any]:
    question = str(payload.get("question", ""))
    return {"answer": f"Governed answer for: {question}", "cited": True}


HANDLERS: dict[str, Handler] = {
    "kyc_cdd": kyc_cdd,
    "sanctions_screening": sanctions_screening,
    "regulatory_reporting": regulatory_reporting,
    "regulatory_change": regulatory_change,
    "disputes_chargeback": disputes_chargeback,
    "agentic_bi": agentic_bi,
}
