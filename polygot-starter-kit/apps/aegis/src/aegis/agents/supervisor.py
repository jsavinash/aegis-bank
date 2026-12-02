"""Multi-agent supervisor (HKMA/McKinsey "agentic coworker" archetype).

A ``Supervisor`` decomposes a goal into a plan, dispatches each step to a
specialist ``Agent``, and aggregates the results. Agents are deterministic and
offline; production swaps them for LangGraph agents / MCP tools.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Protocol


class Agent(Protocol):
    name: str

    def run(self, task: dict[str, Any]) -> dict[str, Any]: ...


@dataclass
class ResearchAgent:
    name: str = "research"

    def run(self, task: dict[str, Any]) -> dict[str, Any]:
        goal = str(task.get("goal", ""))
        return {"summary": f"researched: {goal}", "sources": ["policy", "ledger"]}


@dataclass
class AnalystAgent:
    name: str = "analyst"

    def run(self, task: dict[str, Any]) -> dict[str, Any]:
        score = float(task.get("score", 0.5))
        return {"score": round(score, 4), "findings": ["pattern", "exposure"]}


@dataclass
class WriterAgent:
    name: str = "writer"

    def run(self, task: dict[str, Any]) -> dict[str, Any]:
        goal = str(task.get("goal", ""))
        return {"draft": f"Draft for: {goal}", "citations_required": True}


@dataclass
class Supervisor:
    """Plan + dispatch to specialist agents and aggregate results."""

    agents: dict[str, Agent] = field(default_factory=dict)

    def plan(self, goal: str) -> list[str]:
        text = goal.lower()
        if "fraud" in text or "risk" in text or "aml" in text:
            return ["research", "analyst", "writer"]
        if "regulation" in text or "lexicon" in text or "control" in text:
            return ["research", "analyst"]
        return ["research", "writer"]

    def run(self, goal: str, task: dict[str, Any] | None = None) -> dict[str, Any]:
        payload = dict(task or {})
        payload.setdefault("goal", goal)
        plan = self.plan(goal)
        results = [
            {"agent": name, "output": self.agents[name].run(payload)}
            for name in plan
            if name in self.agents
        ]
        return {"goal": goal, "plan": plan, "results": results, "agents": sorted(self.agents)}


def build_supervisor() -> Supervisor:
    """A supervisor with the default specialist agents."""
    return Supervisor(agents={a.name: a for a in (ResearchAgent(), AnalystAgent(), WriterAgent())})
