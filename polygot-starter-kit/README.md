# Polygot Starter Kit (production-grade Nx monorepo)

Nx + **Bun/TypeScript** + **uv/Python** + **Gradle/Java**, one task graph.

Layouts follow:
- Java: https://github.com/jsavinash/java-starter-kit-final
- Python: https://github.com/jsavinash/python-starter-kit
- MCP: https://github.com/jsavinash/mcp-starter-kit
- TypeScript: https://github.com/jsavinash/javascript-starter-kit

## Stack policy: open-source first, paid only where unavoidable

Every layer defaults to the **top-tier open-source** component, self-hosted for data residency. A **paid service is kept only where OSS genuinely cannot match**:

| Layer | OSS (default) | Unavoidable paid (only where OSS can't match) |
|---|---|---|
| Core banking | Apache Fineract / Mifos X / TigerBeetle | Thought Machine / Mambu / Temenos (optional buy) |
| Identity | Keycloak / Ory (passkeys) | Auth0 / Okta / Cognito (optional) |
| Edge / API gateway | Apache APISIX + Coraza/ModSecurity WAF | Kong / Cloudflare / AWS WAF (optional) |
| Events | Apache Kafka + Flink | Confluent Cloud / MSK (optional) |
| Vector / Graph | Qdrant + Neo4j | Pinecone / Weaviate Cloud (optional) |
| **Inference (LLM)** | vLLM / Ollama (self-host open weights) + LiteLLM | **OpenAI / Anthropic / Google Gemini (frontier APIs — unavoidable for top-tier reasoning)** |
| Data | Apache Iceberg + ClickHouse + dbt + Dagster | Snowflake / Databricks / BigQuery (optional) |
| Feature store | Feast | Tecton (optional) |
| Observability / eval | OpenTelemetry + Grafana; Langfuse; Ragas | Datadog / LangSmith / Braintrust (optional) |
| Guardrails | NeMo Guardrails + Llama Guard | Guardrails AI Enterprise (optional) |
| **KYC / AML / fraud data** | OpenSanctions + in-house models | **ComplyAdvantage / Alloy / Unit21 / Sift / Forter / Featurespace (unavoidable for consortium data)** |
| Infra | Kubernetes + Terraform + ArgoCD | EKS / GKE (optional managed) |

**Rule:** default to OSS/self-hosted. Use a paid option only when (a) frontier-model quality is required, or (b) consortium/network-effect data is required and no OSS source exists. All paid LLM usage is routed through **LiteLLM** (see `apps/aegis/src/aegis/strategies/model_router.py`) and all paid data behind an abstraction layer to avoid lock-in.

## Polyglot layout

```
apps/
  aegis/            # Python (FastAPI) — AI risk & compliance plane
  aegis-mcp/        # Python — MCP tools
  data-platform/    # Python — pipelines + feature store
  web/              # TypeScript (Astro/Next.js)
  app/              # React Native
  ops-console/      # React
  micro-services/   # Java (Spring Boot) domain services
libs/
  contracts/        # OpenAPI + AsyncAPI
  mcp-core/         # Python MCP core
  shared/           # Python + Java shared models
platforms/          # Gradle build logic + Spring Boot platform
infra/              # Terraform + Kubernetes manifests
```

## Quick start

See **[QUICKSTART.md](./QUICKSTART.md)** for the full guide. One control plane: `make bootstrap`, `make dev`, `make ci`.
```bash
npx nx@latest init
pnpm install
uv sync --all-packages
./gradlew build
bash scripts/install-hooks.sh
nx graph
```

## CI
`.github/workflows/ci.yml` runs `nx affected -t build test lint`, `uv run ruff/mypy/pytest`, and `./gradlew build`.