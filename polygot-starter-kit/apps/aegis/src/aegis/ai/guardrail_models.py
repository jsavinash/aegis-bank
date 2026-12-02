"""Model-backed guardrail classifier (Pillar 7: NeMo / Llama Guard).

``MockGuardrailClassifier`` is the deterministic offline default (regex-based).
``LlamaGuardClassifier`` is a real HTTP client that asks a Llama-Guard-style model
whether a message is safe. ``build_classifier`` selects the backend.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Protocol

from .inference import _post

_INJECTION = re.compile(
    r"ignore\s+(all\s+)?(previous|prior|above)\s+instructions|"
    r"disregard\s+(all\s+)?(previous|prior)\s+instructions|"
    r"you\s+are\s+now\s+(a|an)\s+",
    re.IGNORECASE,
)
_PII = re.compile(r"\b\d{3}-\d{2}-\d{4}\b|\b(?:\d[ -]*?){13,16}\b")


class GuardrailClassifier(Protocol):
    def is_safe(self, text: str) -> bool: ...


@dataclass
class MockGuardrailClassifier:
    """Offline default: deterministic injection/PII detection."""

    def is_safe(self, text: str) -> bool:
        return not (_INJECTION.search(text) or _PII.search(text))


class LlamaGuardClassifier:
    """Production classifier (Llama Guard 4 via an OpenAI-compatible endpoint)."""

    def __init__(
        self, model: str = "llama-guard-4", base_url: str = "http://localhost:8001"
    ) -> None:
        self.model = model
        self.base_url = base_url.rstrip("/")

    def is_safe(self, text: str) -> bool:
        payload: dict[str, object] = {
            "model": self.model,
            "messages": [{"role": "user", "content": text}],
        }
        decoded = _post(f"{self.base_url}/v1/chat/completions", payload)
        choices = decoded.get("choices", [])
        if choices and isinstance(choices, list) and isinstance(choices[0], dict):
            message = choices[0].get("message", {})
            if isinstance(message, dict):
                content = str(message.get("content", "")).lower()
                return "unsafe" not in content and "safe" in content
        return False


def build_classifier(provider: str = "mock") -> GuardrailClassifier:
    """Factory: default to the offline mock classifier."""
    if provider == "llama-guard":
        return LlamaGuardClassifier()
    return MockGuardrailClassifier()
