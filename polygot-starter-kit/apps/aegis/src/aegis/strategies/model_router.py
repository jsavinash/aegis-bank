"""Model routing (OSS-first, frontier only where unavoidable).

Default is self-hosted open weights (vLLM/Ollama). Frontier APIs (OpenAI /
Anthropic / Google Gemini) are the unavoidable paid option for top-tier
reasoning and are routed via LiteLLM. Never hard-wire a single vendor.
"""

from dataclasses import dataclass


@dataclass
class Route:
    tier: str
    model: str
    hosted: str  # "self" (OSS) | "frontier" (paid)


ROUTES = {
    # OSS self-hosted (default) — open weights served by vLLM/Ollama
    "local": Route("local", "qwen3-32b", "self"),
    "fast": Route("fast", "qwen3-8b", "self"),
    # Frontier APIs (unavoidable paid) — routed via LiteLLM
    "balanced": Route("balanced", "gemini-4-neon", "frontier"),
    "reasoning": Route("reasoning", "claude-opus-5.5", "frontier"),
}

_STEP_TABLE = {
    "extract": "fast",
    "classify": "fast",
    "score": "fast",
    "reason": "reasoning",
    "narrate": "reasoning",
}


class ModelRouter:
    def route(self, complexity: str) -> Route:
        return ROUTES.get(complexity, ROUTES["balanced"])

    def for_step(self, step: str) -> Route:
        return self.route(_STEP_TABLE.get(step, "balanced"))