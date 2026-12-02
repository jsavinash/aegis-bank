"""Sentinel-RT (reference architecture B): two-path fraud decisioning.

Hot path: deterministic GNN/GBM stand-in, no LLM, <150 ms. Warm path: a
LangGraph-shaped agent that adds a narrative and routes the ambiguous tail to a
human. The hot path never blocks on the warm path.
"""

from __future__ import annotations

from typing import Any

from ._common import Handler, band, breakdown, top_reasons

_FRAUD_WEIGHTS = {
    "velocity_1h": 0.2,
    "device_shared_count": 0.2,
    "device_age_days": 0.2,
    "merchant_risk": 0.2,
    "prior_chargebacks": 0.2,
}


def hot_score(payload: dict[str, Any]) -> dict[str, Any]:
    """Deterministic hot-path score (stand-in for a GNN/GBM)."""
    score, parts = breakdown(payload, _FRAUD_WEIGHTS)
    return {
        "score": round(score, 4),
        "level": band(score),
        "reasons": top_reasons(parts),
        "path": "hot",
        "latency_budget_ms": 150,
    }


def warm_path(payload: dict[str, Any]) -> dict[str, Any]:
    """Warm-path agent: add a narrative and require HITL for the ambiguous tail."""
    hot = hot_score(payload)
    score = float(hot["score"])
    if score >= 0.85:
        verdict = "decline"
    elif score >= 0.5:
        verdict = "step_up"
    else:
        verdict = "approve"
    ambiguous = 0.4 <= score < 0.85
    grounded = bool(payload.get("evidence_ref"))
    narrative = (
        f"Score {score:.2f} ({hot['level']}); recommended {verdict}; reasons {hot['reasons']}."
    )
    return {
        "verdict": verdict,
        "narrative": narrative,
        "grounded": grounded,
        "requires_approval": ambiguous or verdict == "decline",
        "status": "pending_review" if (ambiguous or verdict == "decline") else "cleared",
        "path": "warm",
        "escalate": ambiguous,
    }


def handle(payload: dict[str, Any]) -> dict[str, Any]:
    """Run hot path, then warm path only for the ambiguous tail."""
    hot = hot_score(payload)
    if 0.4 <= float(hot["score"]) < 0.85 or float(hot["score"]) >= 0.85:
        return {"hot": hot, "warm": warm_path(payload)}
    return {"hot": hot, "warm": None}


HANDLERS: dict[str, Handler] = {
    "fraud_warm_path": warm_path,
    "fraud_hot_path": hot_score,
}
