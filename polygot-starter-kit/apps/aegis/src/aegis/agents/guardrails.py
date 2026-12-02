"""Deterministic-first, fail-closed guardrails (Pillar 7 stand-in).

Stand-in for NeMo Guardrails + Llama Guard 4. Deterministic regex/schema checks run
first (microseconds); a model-backed classifier hook is represented but defaults to
fail-closed. Every tool call is screened as untrusted (indirect-injection defence).
Mirrors `GuardrailEngine` in `04_ai_stack_pillars.md` (Pillar 7).
"""

from __future__ import annotations

import re
from collections.abc import Callable
from dataclasses import dataclass

from .contracts import TOOLS

_INJECTION = re.compile(
    r"ignore\s+(all\s+)?(previous|prior|above)\s+instructions|"
    r"disregard\s+(all\s+)?(previous|prior)\s+instructions|"
    r"you\s+are\s+now\s+(a|an)\s+",
    re.IGNORECASE,
)
_PII_SSN = re.compile(r"\b\d{3}-\d{2}-\d{4}\b")
_PII_CARD = re.compile(r"\b(?:\d[ -]*?){13,16}\b")

ModelCheck = Callable[[str], bool]


@dataclass(frozen=True)
class Decision:
    """A guardrail decision: allow, block, or require human approval."""

    allowed: bool
    rule: str
    action: str


_ALLOW = Decision(True, "ok", "allow")


class GuardrailEngine:
    """Fail-closed guardrail engine with input/output/tool-call rails."""

    def __init__(self, fail_closed: bool = True, model_check: ModelCheck | None = None) -> None:
        self.fail_closed = fail_closed
        self._model_check = model_check

    def check_input(self, text: str) -> Decision:
        """Screen untrusted input (alert text, analyst message)."""
        if _INJECTION.search(text):
            return Decision(False, "input.injection", "block")
        if _PII_SSN.search(text) or _PII_CARD.search(text):
            return Decision(False, "input.pii", "block")
        if self._model_check is not None and not self._model_check(text):
            return Decision(False, "input.model", "block")
        return _ALLOW

    def check_output(self, text: str) -> Decision:
        """Screen model output before it reaches a human or a filing."""
        if _INJECTION.search(text):
            return Decision(False, "output.injection", "block")
        if self._model_check is not None and not self._model_check(text):
            return Decision(False, "output.model", "block")
        return _ALLOW

    def check_tool_call(self, tool: str, role: str, args: dict[str, object]) -> Decision:
        """Least-privilege + write-approval gate in front of every MCP call."""
        del args  # args are validated by the tool schema, not the rail
        contract = TOOLS.get(tool)
        if contract is None:
            return self._fail("tool.unknown")
        if role not in contract.roles:
            return Decision(False, "tool.role", "block")
        if contract.write:
            return Decision(True, "tool.write_approval", "require_approval")
        return _ALLOW

    def _fail(self, rule: str) -> Decision:
        if self.fail_closed:
            return Decision(False, rule, "block")
        return Decision(True, rule, "allow")


def build_guardrail_engine(provider: str = "mock", fail_closed: bool = True) -> GuardrailEngine:
    """Factory: engine with a model-backed classifier (offline mock default)."""
    from ..ai.guardrail_models import build_classifier

    classifier = build_classifier(provider)
    return GuardrailEngine(fail_closed=fail_closed, model_check=classifier.is_safe)
