"""Customer service & engagement handlers (7 detailed use cases)."""

from __future__ import annotations

import re
from typing import Any

from ._common import Handler, band, num

_ESCALATE = ("lost", "stolen", "fraud", "unauthorised", "dispute", "scam", "hacked")
_SENTIMENT_NEG = ("angry", "furious", "terrible", "worst", "unacceptable", "cancel")
_SERVICES = {
    "balance": "balance",
    "statement": "statement",
    "pin": "pin_reset",
    "freeze": "freeze",
    "limit": "limit_change",
}


def contact_centre(payload: dict[str, Any]) -> dict[str, Any]:
    """Classify a first-line contact and decide containment vs routing."""
    text = str(payload.get("text", "")).lower()
    channel = str(payload.get("channel", "chat"))
    hits = [k for k in _ESCALATE if k in text]
    intent = "fraud" if hits else "general"
    confidence = round(0.9 if hits else 0.6, 4)
    priority = "high" if intent == "fraud" else "normal"
    return {
        "intent": intent,
        "confidence": confidence,
        "contain": intent == "general",
        "priority": priority,
        "matched_terms": hits,
        "channel": channel,
        "route_to": "fraud_ops" if intent == "fraud" else "tier1",
    }


def account_card_servicing(payload: dict[str, Any]) -> dict[str, Any]:
    """Authorise a routine account/card action under policy."""
    action = str(payload.get("action", "")).lower()
    canonical = _SERVICES.get(action, action)
    known = canonical in set(_SERVICES.values())
    requires_approval = canonical in {"freeze", "limit_change"}
    return {
        "action": canonical,
        "known": known,
        "allowed": known,
        "requires_approval": requires_approval,
        "reason": "write_action"
        if requires_approval
        else "read_action"
        if known
        else "unknown_action",
    }


def agent_assist(payload: dict[str, Any]) -> dict[str, Any]:
    """Suggest a next-best action for a human agent mid-call."""
    sentiment = num(payload, "sentiment", 0.5)
    sentiment_band = band(1.0 - sentiment)
    if sentiment < 0.4:
        action, rationale = "de_escalate", "negative_sentiment"
    elif num(payload, "intent_score") > 0.7:
        action, rationale = "upsell", "high_intent"
    else:
        action, rationale = "hold", "neutral"
    return {
        "next_best_action": action,
        "confidence": 0.7,
        "rationale": rationale,
        "sentiment_band": sentiment_band,
        "talk_track": "Acknowledge, then resolve."
        if action == "de_escalate"
        else "Offer relevant product.",
    }


def voice_banking(payload: dict[str, Any]) -> dict[str, Any]:
    """Turn a spoken money request into a structured, confirmable instruction."""
    text = str(payload.get("text", "")).lower()
    amount = num(payload, "amount")
    if "bill" in text:
        kind = "billpay"
    elif "pay" in text or "send" in text or "transfer" in text:
        kind = "transfer"
    else:
        kind = "unknown"
    payee = _first_payee(text)
    return {
        "kind": kind,
        "amount": amount,
        "payee": payee,
        "currency": str(payload.get("currency", "USD")),
        "confirm_required": True,
        "confidence": 0.8 if kind != "unknown" else 0.3,
    }


def _first_payee(text: str) -> str | None:
    match = re.search(r"\b(?:to|payee)\s+([a-z0-9]+)", text)
    return match.group(1) if match else None


def complaints(payload: dict[str, Any]) -> dict[str, Any]:
    """Recognise, categorise, prioritise and draft a complaint response."""
    text = str(payload.get("text", "")).lower()
    if "fraud" in text or "unauthorised" in text:
        category, priority = "fraud", "high"
    elif "wait" in text or "delay" in text or "hours" in text:
        category, priority = "service", "normal"
    else:
        category, priority = "billing", "normal"
    draft = f"Complaint acknowledged ({category}). Reference {payload.get('ref', 'auto')}."
    return {
        "category": category,
        "priority": priority,
        "draft": draft,
        "sla_hours": 4 if priority == "high" else 24,
        "requires_approval": priority == "high",
    }


def digital_human(payload: dict[str, Any]) -> dict[str, Any]:
    """Answer a product question or escalate when out of scope."""
    topic = str(payload.get("topic", "")).lower()
    known = topic in {"rates", "fees", "hours", "limits"}
    answer = {
        "rates": "Current savings rate is published on the rates page.",
        "fees": "Standard account fees are listed in the fee schedule.",
        "hours": "Support is available 24/7.",
        "limits": "Transfer limits depend on your tier.",
    }.get(topic, "Let me connect you to a specialist.")
    return {"answer": answer, "escalate": not known, "topic": topic or "general"}


def financial_coaching(payload: dict[str, Any]) -> dict[str, Any]:
    """Produce personalised coaching from a wellness score and goals."""
    score = num(payload, "wellness_score", 0.5)
    wellness = band(1.0 - score)
    goal = str(payload.get("goal", "general"))
    tips = {
        "low": ["Build an emergency fund", "Track monthly spend"],
        "medium": ["Automate savings", "Review subscriptions"],
        "high": ["Increase retirement contributions", "Diversify"],
    }[wellness]
    return {
        "guidance": f"wellness {wellness}",
        "personalised": True,
        "goal": goal,
        "tips": tips,
        "agents": ["spending", "savings", "goals"],
    }


HANDLERS: dict[str, Handler] = {
    "contact_centre": contact_centre,
    "account_card_servicing": account_card_servicing,
    "agent_assist": agent_assist,
    "voice_banking": voice_banking,
    "complaints": complaints,
    "digital_human": digital_human,
    "financial_coaching": financial_coaching,
}
