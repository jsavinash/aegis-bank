"""Lending & credit handlers (detailed origination, underwriting, scoring)."""

from __future__ import annotations

from typing import Any

from ._common import Handler, band, flag, num, weighted

_ALT_WEIGHTS = {"rent_payments": 0.4, "util": 0.3, "tenure": 0.3}


def loan_origination(payload: dict[str, Any]) -> dict[str, Any]:
    """Drive a loan application through collect -> verify -> recommend."""
    verified = flag(payload, "verified")
    score = num(payload, "score")
    if not verified:
        decision, stage = "pending_docs", "collect"
    elif score >= 0.65:
        decision, stage = "approve", "recommend"
    else:
        decision, stage = "refer", "recommend"
    return {
        "decision": decision,
        "stage": stage,
        "stages": ["collect", "verify", "recommend"],
        "score": round(score, 4),
        "conditions": [] if decision == "approve" else ["manual_review"],
    }


def credit_underwriting(payload: dict[str, Any]) -> dict[str, Any]:
    """Draft an underwriting decision and memo for human review."""
    score = num(payload, "score")
    debt = num(payload, "debt_ratio")
    decision = "approve" if score >= 0.65 and debt <= 0.4 else "refer"
    memo = (
        f"{'Approve' if decision == 'approve' else 'Refer'}; score {score:.2f}, "
        f"debt ratio {debt:.2f}."
    )
    return {
        "decision": decision,
        "memo": memo,
        "human_review": True,
        "conditions": [] if decision == "approve" else ["reduce_debt", "add_collateral"],
        "fair_lending_check": True,
    }


def income_verification(payload: dict[str, Any]) -> dict[str, Any]:
    """Verify income documents and flag issues."""
    document = str(payload.get("document", "")).lower()
    has_paystub = "paystub" in document or "payslip" in document
    has_bank = "bank" in document or "statement" in document
    verified = has_paystub or has_bank
    issues = [] if verified else ["missing_paystub_or_bank_statement"]
    return {
        "verified": verified,
        "issues": issues,
        "documents": [d for d, ok in (("paystub", has_paystub), ("bank", has_bank)) if ok],
        "confidence": 0.9 if verified else 0.4,
    }


def alt_data_scoring(payload: dict[str, Any]) -> dict[str, Any]:
    """Score a thin-file applicant from alternative data."""
    score = weighted(payload, _ALT_WEIGHTS)
    return {
        "score": round(score, 4),
        "level": band(score),
        "thin_file": True,
        "decision": "approve" if score >= 0.6 else "refer",
        "factors": sorted(_ALT_WEIGHTS),
    }


def collections(payload: dict[str, Any]) -> dict[str, Any]:
    """Choose a collections approach for an overdue account."""
    hardship = flag(payload, "hardship")
    days = num(payload, "days_past_due")
    if hardship:
        action, tone = "hardship_plan", "supportive"
    elif days > 60:
        action, tone = "recovery", "firm"
    else:
        action, tone = "reminder", "friendly"
    return {
        "action": action,
        "tone": tone,
        "channel": "voice",
        "days_past_due": days,
        "approval_required": action == "hardship_plan",
    }


def sme_creditworthiness(payload: dict[str, Any]) -> dict[str, Any]:
    """Fast credit assessment for a small business."""
    score = num(payload, "score")
    turnover = num(payload, "turnover")
    decision = "approve" if score >= 0.6 else "refer"
    return {
        "decision": decision,
        "score": round(score, 4),
        "turnover": turnover,
        "latency_ms": 800,
        "conditions": [] if decision == "approve" else ["request_accounts"],
    }


HANDLERS: dict[str, Handler] = {
    "loan_origination": loan_origination,
    "credit_underwriting": credit_underwriting,
    "income_verification": income_verification,
    "alt_data_scoring": alt_data_scoring,
    "collections": collections,
    "sme_creditworthiness": sme_creditworthiness,
}
