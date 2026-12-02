"""Wealth & private banking handlers (copilot, rebalance, planning, tax)."""

from __future__ import annotations

from typing import Any

from ._common import Handler, num


def rm_copilot(payload: dict[str, Any]) -> dict[str, Any]:
    drift = num(payload, "drift")
    action = "rebalance" if drift > 0.1 else "hold"
    return {"next_best_action": action, "drift": round(drift, 4)}


def robo_rebalance(payload: dict[str, Any]) -> dict[str, Any]:
    target = dict(payload.get("target", {}))
    current = dict(payload.get("current", {}))
    trades = [
        {"symbol": s, "to": w, "from": current.get(s, 0.0)}
        for s, w in target.items()
        if abs(w - current.get(s, 0.0)) > 0.01
    ]
    return {"trades": trades, "auto": True}


def financial_planning(payload: dict[str, Any]) -> dict[str, Any]:
    goal = str(payload.get("goal", "retirement"))
    return {"plan": f"multi-agent plan for {goal}", "agents": ["goals", "risk", "tax"]}


def tax_loss_harvesting(payload: dict[str, Any]) -> dict[str, Any]:
    holdings = list(payload.get("holdings", []))
    candidates = [h for h in holdings if num(h, "unrealized") < 0]
    return {"candidates": candidates, "harvest": bool(candidates)}


def market_scenario(payload: dict[str, Any]) -> dict[str, Any]:
    shock = num(payload, "shock")
    return {"scenario": "rate shock", "impact": round(shock, 4), "simulation": True}


HANDLERS: dict[str, Handler] = {
    "rm_copilot": rm_copilot,
    "robo_rebalance": robo_rebalance,
    "financial_planning": financial_planning,
    "tax_loss_harvesting": tax_loss_harvesting,
    "market_scenario": market_scenario,
}
