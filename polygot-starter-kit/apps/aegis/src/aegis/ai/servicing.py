"""Customer service & engagement handlers (7 use cases)."""

from __future__ import annotations

from typing import Any

from ._common import Handler, band, num

_ESCALATE = ("lost", "stolen", "fraud", "unauthorised", "dispute", "scam")


def contact_centre(payload: dict[str, Any]) -> dict[str, Any]:
    text = str(payload.get("text", "")).lower()
    intent = "fraud" if any(k in text for k in _ESCALATE) else "general"
    confidence = 0.9 if intent == "fraud" else 0.6
    return {"intent": intent, "confidence": confidence, "contain": intent == "general"}


def account_card_servicing(payload: dict[str, Any]) -> dict[str, Any]:
    action = str(payload.get("action", ""))
    allowed = action in {"balance", "statement", "pin_reset", "freeze"}
    return {"action": action, "allowed": allowed, "requires_approval": action == "freeze"}


def agent_assist(payload: dict[str, Any]) -> dict[str, Any]:
    sentiment = num(payload, "sentiment")
    return {"next_best_action": "de_escalate" if sentiment < 0.4 else "upsell", "confidence": 0.7}


def voice_banking(payload: dict[str, Any]) -> dict[str, Any]:
    text = str(payload.get("text", "")).lower()
    if "bill" in text:
        kind = "billpay"
    elif "pay" in text or "send" in text:
        kind = "transfer"
    else:
        kind = "unknown"
    return {"kind": kind, "amount": num(payload, "amount"), "confirm_required": True}


def complaints(payload: dict[str, Any]) -> dict[str, Any]:
    text = str(payload.get("text", "")).lower()
    category = "fraud" if "fraud" in text else "service" if "wait" in text else "billing"
    priority = "high" if category == "fraud" else "normal"
    return {
        "category": category,
        "priority": priority,
        "draft": f"Complaint acknowledged ({category}).",
    }


def digital_human(payload: dict[str, Any]) -> dict[str, Any]:
    known = str(payload.get("topic", "")) in {"rates", "fees", "hours"}
    return {
        "answer": "Here is the answer." if known else "Let me connect you.",
        "escalate": not known,
    }


def financial_coaching(payload: dict[str, Any]) -> dict[str, Any]:
    score = num(payload, "wellness_score")
    band_ = band(1.0 - score)
    return {"guidance": f"wellness {band_}", "personalised": True}


HANDLERS: dict[str, Handler] = {
    "contact_centre": contact_centre,
    "account_card_servicing": account_card_servicing,
    "agent_assist": agent_assist,
    "voice_banking": voice_banking,
    "complaints": complaints,
    "digital_human": digital_human,
    "financial_coaching": financial_coaching,
}
