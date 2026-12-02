"""Payments, treasury & operations handlers (initiation, reconciliation, repair)."""

from __future__ import annotations

from typing import Any

from ._common import Handler, num


def payment_initiation(payload: dict[str, Any]) -> dict[str, Any]:
    amount = num(payload, "amount")
    mandate = num(payload, "mandate_limit")
    within = amount <= mandate
    return {"within_mandate": within, "action": "release" if within else "refer", "amount": amount}


def treasury_monitoring(payload: dict[str, Any]) -> dict[str, Any]:
    liquidity = num(payload, "liquidity")
    return {"status": "low" if liquidity < 0.2 else "ok", "escalate": liquidity < 0.2}


def reconciliation(payload: dict[str, Any]) -> dict[str, Any]:
    records = list(payload.get("records", []))
    seen: dict[str, int] = {}
    breaks = []
    for r in records:
        key = str(r.get("id", ""))
        seen[key] = seen.get(key, 0) + 1
    breaks = [k for k, v in seen.items() if v != 2]
    return {"breaks": breaks, "resolved": not breaks}


def payment_repair(payload: dict[str, Any]) -> dict[str, Any]:
    instruction = str(payload.get("instruction", ""))
    repaired = instruction.strip().upper()
    return {"repaired": repaired, "changed": repaired != instruction}


def trade_doc_exam(payload: dict[str, Any]) -> dict[str, Any]:
    doc = str(payload.get("document", ""))
    consistent = "lc" in doc.lower()
    return {"consistent": consistent, "discrepancies": [] if consistent else ["missing LC ref"]}


def cashflow_forecast(payload: dict[str, Any]) -> dict[str, Any]:
    flows = list(payload.get("flows", []))
    projection = [round(num(f, "amount"), 2) for f in flows]
    return {"projection": projection, "scenario": "base"}


HANDLERS: dict[str, Handler] = {
    "payment_initiation": payment_initiation,
    "treasury_monitoring": treasury_monitoring,
    "reconciliation": reconciliation,
    "payment_repair": payment_repair,
    "trade_doc_exam": trade_doc_exam,
    "cashflow_forecast": cashflow_forecast,
}
