"""Payments, treasury & operations handlers (detailed initiation, recon, repair)."""

from __future__ import annotations

from typing import Any

from ._common import Handler, num


def payment_initiation(payload: dict[str, Any]) -> dict[str, Any]:
    """Release a payment only within the mandate, else refer."""
    amount = num(payload, "amount")
    mandate = num(payload, "mandate_limit")
    within = amount <= mandate
    return {
        "within_mandate": within,
        "action": "release" if within else "refer",
        "amount": amount,
        "mandate_limit": mandate,
        "reason": "within_limit" if within else "exceeds_mandate",
        "approval_required": not within,
    }


def treasury_monitoring(payload: dict[str, Any]) -> dict[str, Any]:
    """Monitor liquidity and escalate when low."""
    liquidity = num(payload, "liquidity")
    low = liquidity < 0.2
    return {
        "status": "low" if low else "ok",
        "escalate": low,
        "liquidity": round(liquidity, 4),
        "buffer": round(max(0.0, 0.2 - liquidity), 4),
        "playbook": "draw_credit_line" if low else "monitor",
    }


def reconciliation(payload: dict[str, Any]) -> dict[str, Any]:
    """Match records and list the breaks (ids not appearing exactly twice)."""
    records = list(payload.get("records", []))
    counts: dict[str, int] = {}
    for record in records:
        key = str(record.get("id", ""))
        counts[key] = counts.get(key, 0) + 1
    breaks = sorted(k for k, v in counts.items() if v != 2)
    return {
        "breaks": breaks,
        "resolved": not breaks,
        "matched": len(records) - len(breaks),
        "total": len(records),
    }


def payment_repair(payload: dict[str, Any]) -> dict[str, Any]:
    """Clean a malformed payment instruction."""
    instruction = str(payload.get("instruction", ""))
    repaired = " ".join(instruction.strip().upper().split())
    return {
        "repaired": repaired,
        "changed": repaired != instruction,
        "issues": [] if repaired == instruction else ["whitespace_case"],
    }


def trade_doc_exam(payload: dict[str, Any]) -> dict[str, Any]:
    """Examine a trade document for consistency."""
    document = str(payload.get("document", "")).lower()
    consistent = "lc" in document or "letter of credit" in document
    return {
        "consistent": consistent,
        "discrepancies": [] if consistent else ["missing_lc_reference"],
        "document": payload.get("document", ""),
        "approval_required": not consistent,
    }


def cashflow_forecast(payload: dict[str, Any]) -> dict[str, Any]:
    """Project cash flow from expected inflows/outflows."""
    flows = list(payload.get("flows", []))
    projection = [round(num(f, "amount"), 2) for f in flows]
    closing = round(sum(projection), 2)
    return {
        "projection": projection,
        "closing_balance": closing,
        "scenario": str(payload.get("scenario", "base")),
        "shortfall": closing < 0,
    }


HANDLERS: dict[str, Handler] = {
    "payment_initiation": payment_initiation,
    "treasury_monitoring": treasury_monitoring,
    "reconciliation": reconciliation,
    "payment_repair": payment_repair,
    "trade_doc_exam": trade_doc_exam,
    "cashflow_forecast": cashflow_forecast,
}
