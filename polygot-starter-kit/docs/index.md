# Polygot Starter Kit

Production-grade Nx monorepo (Bun/TS, uv/Python, Gradle/Java).

## Stack policy: open-source first, paid only where unavoidable

This kit mirrors the Aegis Bank documentation (`../../aegis-documentation/`):
every layer defaults to the **top-tier open-source** component, self-hosted for
data residency. Paid services are kept **only where OSS cannot match**:

- **Frontier LLM APIs** (OpenAI / Anthropic / Google Gemini) — routed via LiteLLM
  alongside self-hosted open weights (vLLM/Ollama). See
  `apps/aegis/src/aegis/strategies/model_router.py`.
- **Consortium KYC/AML/fraud data** (ComplyAdvantage / Alloy / Unit21 / Sift /
  Forter / Featurespace) — behind a data abstraction; OpenSanctions + in-house
  models are the OSS default.

Full layer-by-layer mapping: see the repo `README.md` and
`../../aegis-documentation/03_system_and_architecture/02_tech_choices_and_adrs/01_full_stack_and_infra_tech_choices.md`.