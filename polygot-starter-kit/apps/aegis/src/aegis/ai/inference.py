"""Inference layer (Pillar 5): real HTTP LLM clients + offline-safe default.

Production serves open weights via Ollama/vLLM and routes frontier APIs through a
LiteLLM gateway. These adapters perform real HTTP calls (urllib, no extra deps);
offline (tests/CI) uses ``MockLLM``. ``RouterLLM`` selects a backend per task step
and ``complete_json`` enforces a JSON-object response.
"""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from dataclasses import dataclass
from typing import Protocol


class BaseLLM(Protocol):
    """A minimal text-completion contract every backend satisfies."""

    def complete(self, prompt: str, *, schema: str | None = None) -> str: ...


def _post(url: str, payload: dict[str, object], timeout: float = 30.0) -> dict[str, object]:
    """POST JSON and return the decoded JSON object; wrap network errors."""
    data = json.dumps(payload).encode("utf-8")
    request = urllib.request.Request(
        url, data=data, headers={"Content-Type": "application/json"}, method="POST"
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:  # noqa: S310
            body = response.read().decode("utf-8")
    except (urllib.error.URLError, TimeoutError) as exc:
        raise RuntimeError(f"LLM backend unreachable at {url}: {exc}") from exc
    decoded: dict[str, object] = json.loads(body)
    return decoded


@dataclass
class MockLLM:
    """Deterministic offline stand-in; returns a schema-valid stub."""

    prefix: str = "mock"

    def complete(self, prompt: str, *, schema: str | None = None) -> str:
        if schema is not None:
            return f'{{"ok": true, "schema": "{schema}"}}'
        return f"{self.prefix}:{prompt[:48]}"


class OllamaLLM:
    """Self-hosted open weights via Ollama (``/api/generate``)."""

    def __init__(self, model: str = "qwen3-8b", base_url: str = "http://localhost:11434") -> None:
        self.model = model
        self.base_url = base_url.rstrip("/")

    def complete(self, prompt: str, *, schema: str | None = None) -> str:
        payload: dict[str, object] = {"model": self.model, "prompt": prompt, "stream": False}
        if schema is not None:
            payload["format"] = "json"
        decoded = _post(f"{self.base_url}/api/generate", payload)
        return str(decoded.get("response", ""))


class VLLMLLM:
    """Self-hosted open weights at scale (``/v1/completions``)."""

    def __init__(self, model: str = "qwen3-32b", base_url: str = "http://localhost:8001") -> None:
        self.model = model
        self.base_url = base_url.rstrip("/")

    def complete(self, prompt: str, *, schema: str | None = None) -> str:
        payload: dict[str, object] = {"model": self.model, "prompt": prompt, "max_tokens": 512}
        decoded = _post(f"{self.base_url}/v1/completions", payload)
        choices = decoded.get("choices", [])
        if choices and isinstance(choices, list):
            first = choices[0]
            if isinstance(first, dict):
                return str(first.get("text", ""))
        return ""


class LiteLLMLLM:
    """Frontier APIs routed through a LiteLLM gateway (``/v1/chat/completions``)."""

    def __init__(self, model: str = "gpt-4o", base_url: str = "http://localhost:4000") -> None:
        self.model = model
        self.base_url = base_url.rstrip("/")

    def complete(self, prompt: str, *, schema: str | None = None) -> str:
        payload: dict[str, object] = {
            "model": self.model,
            "messages": [{"role": "user", "content": prompt}],
        }
        decoded = _post(f"{self.base_url}/v1/chat/completions", payload)
        choices = decoded.get("choices", [])
        if choices and isinstance(choices, list):
            first = choices[0]
            if isinstance(first, dict):
                message = first.get("message", {})
                if isinstance(message, dict):
                    return str(message.get("content", ""))
        return ""


class RouterLLM:
    """Route a task step to a backend; default backend for direct calls."""

    def __init__(
        self, backends: dict[str, BaseLLM], default: BaseLLM, budget: object = None
    ) -> None:
        self.backends = backends
        self.default = default
        self.budget = budget

    def for_step(self, step: str) -> BaseLLM:
        return self.backends.get(step, self.default)

    def complete(self, prompt: str, *, schema: str | None = None) -> str:
        if self.budget is not None:
            self.budget.charge(len(prompt) // 4 + 1)  # type: ignore[attr-defined]
        return self.default.complete(prompt, schema=schema)


def complete_json(llm: BaseLLM, prompt: str, *, schema: str = "object") -> dict[str, object]:
    """Complete and parse a JSON-object response (raises on invalid JSON)."""
    raw = llm.complete(prompt, schema=schema)
    decoded: dict[str, object] = json.loads(raw)
    return decoded


def build_llm(provider: str = "mock", **kwargs: object) -> BaseLLM:
    """Factory: return the configured backend, defaulting to the offline mock."""
    if provider == "ollama":
        return OllamaLLM(**kwargs)  # type: ignore[arg-type]
    if provider == "vllm":
        return VLLMLLM(**kwargs)  # type: ignore[arg-type]
    if provider == "litellm":
        return LiteLLMLLM(**kwargs)  # type: ignore[arg-type]
    return MockLLM()
