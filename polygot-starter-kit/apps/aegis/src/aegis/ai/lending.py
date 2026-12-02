"""Lending & credit handlers: origination, underwriting, verification, scoring."""

from __future__ import annotations

from typing import Any

from ._common import Handler, band, flag, num, weighted


def loan_origination(payload: dict[str, Any]) -> dict[str, Any]:
    verified = flag(payload, "verified")
    score = num(payload, "score")
    decision = "approve" if verified and score >= 0.65 else "refer" if verified else "pending_docs"
    return {"decision": decision, "stages": ["collect", "verify", "recommend"]}


def credit_underwriting(payload: dict[str, Any]) -> dict[str, Any]:
    score = num(payload, "score")
    memo = f"Approve; score {score:.2f}." if score >= 0.65 else "Refer; score below policy."
    return {"decision": "approve" if score >= 0.65 else "refer", "memo": memo, "human_review": True}


def income_verification(payload: dict[str, Any]) -> dict[str, Any]:
    doc = str(payload.get("document", ""))
    verified = bool(doc) and "paystub" in doc.lower()
    return {"verified": verified, "issues": [] if verified else ["missing paystub"]}


def alt_data_scoring(payload: dict[str, Any]) -> dict[str, Any]:
    score = weighted(payload, {"rent_payments": 0.4, "util": 0.3, "tenure": 0.3})
    return {"score": round(score, 4), "level": band(score), "thin_file": True}


def collections(payload: dict[str, Any]) -> dict[str, Any]:
    hardship = flag(payload, "hardship")
    return {"action": "hardship_plan" if hardship else "reminder", "channel": "voice"}


def sme_creditworthiness(payload: dict[str, Any]) -> dict[str, Any]:
    score = num(payload, "score")
    return {"decision": "approve" if score >= 0.6 else "refer", "latency_ms": 800}


HANDLERS: dict[str, Handler] = {
    "loan_origination": loan_origination,
    "credit_underwriting": credit_underwriting,
    "income_verification": income_verification,
    "alt_data_scoring": alt_data_scoring,
    "collections": collections,
    "sme_creditworthiness": sme_creditworthiness,
}
