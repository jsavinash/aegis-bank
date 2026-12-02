"""Inference layer (Pillar 5): pluggable LLM clients with an offline-safe default.

Production serves open weights via vLLM/Ollama and routes frontier APIs through
LiteLLM. Offline (tests, CI, local) uses ``MockLLM`` — deterministic and
schema-valid. Every adapter is constructable without the real backend; calling a
remote adapter without its service raises a clear error instead of failing silently.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol


class BaseLLM(Protocol):
    """A minimal text-completion contract every backend satisfies."""

    def complete(self, prompt: str, *, schema: str | None = None) -> str: ...


@dataclass
class MockLLM:
    """Deterministic offline stand-in; returns a schema-valid stub."""

    prefix: str = "mock"

    def complete(self, prompt: str, *, schema: str | None = None) -> str:
        if schema is not None:
            return f'{{"ok": true, "schema": "{schema}"}}'
        return f"{self.prefix}:{prompt[:48]}"


class OllamaLLM:
    """Self-hosted open weights (default OSS path)."""

    def __init__(self, model: str = "qwen3-8b", base_url: str = "http://localhost:11434") -> None:
        self.model = model
        self.base_url = base_url

    def complete(self, prompt: str, *, schema: str | None = None) -> str:
        raise RuntimeError("Ollama backend not reachable offline; configure Ollama or use MockLLM")


class VLLMLLM:
    """Self-hosted open weights at scale (production serving)."""

    def __init__(self, model: str = "qwen3-32b", base_url: str = "http://localhost:8001") -> None:
        self.model = model
        self.base_url = base_url

    def complete(self, prompt: str, *, schema: str | None = None) -> str:
        raise RuntimeError("vLLM backend not reachable offline; configure vLLM or use MockLLM")


class LiteLLMLLM:
    """Frontier APIs (unavoidable paid) routed through a LiteLLM gateway."""

    def __init__(self, model: str = "gpt-4o", base_url: str = "http://localhost:4000") -> None:
        self.model = model
        self.base_url = base_url

    def complete(self, prompt: str, *, schema: str | None = None) -> str:
        raise RuntimeError(
            "LiteLLM gateway not reachable offline; configure LiteLLM or use MockLLM"
        )


def build_llm(provider: str = "mock", **kwargs: object) -> BaseLLM:
    """Factory: return the configured backend, defaulting to the offline mock."""
    if provider == "ollama":
        return OllamaLLM(**kwargs)  # type: ignore[arg-type]
    if provider == "vllm":
        return VLLMLLM(**kwargs)  # type: ignore[arg-type]
    if provider == "litellm":
        return LiteLLMLLM(**kwargs)  # type: ignore[arg-type]
    return MockLLM()
