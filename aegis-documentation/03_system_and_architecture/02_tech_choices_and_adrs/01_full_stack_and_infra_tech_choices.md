# Full-Stack and Infrastructure Tech Choices

**Policy: open-source first, paid only where unavoidable.** Every layer defaults to the top-tier open-source component that is the de-facto standard in its category (Apache-2.0 / MPL-2.0 / MIT / AGPL / GPLv3), self-hosted for data residency. A **paid option is kept only where OSS genuinely cannot match** — primarily frontier LLM APIs (best reasoning/quality) and consortium KYC/AML/fraud data (network-effect coverage). Everything else is OSS.

## Summary

| Layer | Open-source choice (preferred) | License | Unavoidable paid option (only where OSS can't match) |
|---|---|---|---|
| **Core banking** | Apache Fineract / Mifos X (or TigerBeetle) | Apache-2.0 / MPL-2.0 | Thought Machine / Mambu / Temenos (optional buy) |
| **Transactional services** | Java (Spring Boot / Quarkus) | Apache-2.0 | — |
| **AI / services** | Python (FastAPI, LangGraph, LlamaIndex) | MIT / Apache-2.0 | — |
| **Channels** | TypeScript (React Native/Flutter, Next.js) | MIT | — |
| **BFF** | GraphQL (Apollo Server) + REST | MIT | — |
| **Identity** | Keycloak / Ory (passkeys) | Apache-2.0 | Auth0 / Okta / Cognito (optional) |
| **Edge / API gateway** | Apache APISIX + Coraza/ModSecurity WAF | Apache-2.0 | Kong Enterprise / Cloudflare / AWS WAF (optional) |
| **Events** | Apache Kafka + Flink | Apache-2.0 | Confluent Cloud / MSK (optional) |
| **Vector / Graph** | Qdrant + Neo4j | Apache-2.0 / GPLv3 | Pinecone / Weaviate Cloud (optional) |
| **Inference (LLM)** | vLLM / Ollama (self-host open weights) + LiteLLM | Apache-2.0 / MIT | **OpenAI / Anthropic / Google Gemini (frontier APIs — unavoidable for top-tier reasoning)** |
| **Data** | Apache Iceberg on S3 + ClickHouse + dbt + Dagster | Apache-2.0 | Snowflake / Databricks / BigQuery (optional) |
| **Feature store** | Feast | Apache-2.0 | Tecton (optional) |
| **Observability / eval** | OpenTelemetry + Grafana; Langfuse; Ragas | Apache-2.0 / AGPL / MIT | Datadog / LangSmith / Braintrust (optional) |
| **Guardrails** | NVIDIA NeMo Guardrails + Llama Guard | Apache-2.0 | Guardrails AI Enterprise (optional) |
| **KYC / AML / fraud data** | OpenSanctions + in-house models | ODbL / Apache-2.0 | **ComplyAdvantage / Alloy / Unit21 / Sift / Forter / Featurespace (unavoidable for consortium/network data)** |
| **Infra** | Kubernetes + Terraform + ArgoCD | Apache-2.0 | EKS / GKE (optional managed) |

**Rule:** default to OSS/self-hosted. Use a paid option only when (a) frontier-model quality is required, or (b) consortium/network-effect data is required and no OSS source exists. All paid usage is routed through LiteLLM (models) or an abstraction layer (data) to avoid lock-in.