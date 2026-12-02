"""Wealth & private banking handlers (detailed copilot, rebalance, planning)."""

from __future__ import annotations

from typing import Any

from ._common import Handler, num


def rm_copilot(payload: dict[str, Any]) -> dict[str, Any]:
    """Recommend a next-best action for a relationship manager."""
    drift = num(payload, "drift")
    aum = num(payload, "aum")
    if drift > 0.1:
        action, reason = "rebalance", "allocation_drift"
    elif drift < -0.1:
        action, reason = "review", "underweight"
    else:
        action, reason = "hold", "on_target"
    return {
        "next_best_action": action,
        "reason": reason,
        "drift": round(drift, 4),
        "aum": aum,
        "talking_points": [f"drift {drift:.2f}", "review tax impact"],
    }


def robo_rebalance(payload: dict[str, Any]) -> dict[str, Any]:
    """Generate the trades to return a portfolio to its target mix."""
    target = dict(payload.get("target", {}))
    current = dict(payload.get("current", {}))
    symbols = set(target) | set(current)
    trades = []
    for symbol in sorted(symbols):
        to = float(target.get(symbol, 0.0))
        frm = float(current.get(symbol, 0.0))
        if abs(to - frm) > 0.01:
            trades.append({"symbol": symbol, "from": frm, "to": to, "delta": round(to - frm, 4)})
    return {
        "trades": trades,
        "auto": True,
        "turnover": round(sum(abs(t["delta"]) for t in trades), 4),
        "tax_aware": bool(payload.get("tax_aware", False)),
    }


def financial_planning(payload: dict[str, Any]) -> dict[str, Any]:
    """Build a coordinated multi-agent financial plan."""
    goal = str(payload.get("goal", "retirement"))
    horizon = num(payload, "horizon_years", 10)
    risk = str(payload.get("risk", "balanced"))
    return {
        "plan": f"multi-agent plan for {goal}",
        "agents": ["goals", "risk", "tax"],
        "horizon_years": horizon,
        "risk_profile": risk,
        "milestones": ["emergency_fund", "debt_paydown", "invest"],
    }


def tax_loss_harvesting(payload: dict[str, Any]) -> dict[str, Any]:
    """Find holdings at a loss that can be harvested for tax."""
    holdings = list(payload.get("holdings", []))
    candidates = [h for h in holdings if num(h, "unrealized") < 0]
    harvest = bool(candidates)
    return {
        "candidates": candidates,
        "harvest": harvest,
        "estimated_benefit": round(sum(abs(num(h, "unrealized")) for h in candidates), 2),
        "wash_sale_window_days": 30,
    }


def market_scenario(payload: dict[str, Any]) -> dict[str, Any]:
    """Simulate a market shock and estimate portfolio impact."""
    shock = num(payload, "shock")
    equity = num(payload, "equity_weight", 0.6)
    impact = round(shock * equity, 4)
    return {
        "scenario": "rate shock",
        "shock": round(shock, 4),
        "impact": impact,
        "simulation": True,
        "hedge": "reduce_duration" if impact > 0.1 else "none",
    }


HANDLERS: dict[str, Handler] = {
    "rm_copilot": rm_copilot,
    "robo_rebalance": robo_rebalance,
    "financial_planning": financial_planning,
    "tax_loss_harvesting": tax_loss_harvesting,
    "market_scenario": market_scenario,
}
