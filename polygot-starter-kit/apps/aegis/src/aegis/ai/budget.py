"""Cost controls (token/GPU budget) for the AI plane.

A ``TokenBudget`` caps spend per run; ``RouterLLM`` charges each completion and
raises ``BudgetExceeded`` when the limit is hit (fail-closed on runaway cost).
"""

from __future__ import annotations

from dataclasses import dataclass


class BudgetExceeded(RuntimeError):
    """Raised when a token budget is exhausted."""


@dataclass
class TokenBudget:
    """A simple token counter with a hard limit."""

    limit: int
    used: int = 0

    def charge(self, tokens: int) -> None:
        self.used += max(0, tokens)
        if self.used > self.limit:
            raise BudgetExceeded(f"token budget exceeded: {self.used}/{self.limit}")

    def remaining(self) -> int:
        return max(0, self.limit - self.used)
