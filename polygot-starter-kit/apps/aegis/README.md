# aegis

AI risk & compliance service (Python / FastAPI).

**Stack policy:** open-source first, self-hosted. The only unavoidable paid
dependencies are frontier LLM APIs (OpenAI / Anthropic / Google Gemini, routed
via LiteLLM) and consortium KYC/AML/fraud data (ComplyAdvantage / Alloy /
Unit21 / Sift / Forter / Featurespace). Defaults are OSS: self-hosted open
weights (vLLM/Ollama) and OpenSanctions + in-house models — see
`aegis/settings.py` and `aegis/strategies/model_router.py`.