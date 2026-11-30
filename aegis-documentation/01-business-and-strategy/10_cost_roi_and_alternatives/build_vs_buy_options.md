# Build vs Adopt Options

> **Scope:** all features + AI use cases are in scope per [`in_scope_and_out_of_scope.md`](../05_scope_and_boundaries/in_scope_and_out_of_scope.md); out of scope: physical branches, proprietary payment scheme, own core-ledger build.

## Decision framework

Score each component on: **strategic differentiation**, **commodity maturity**, **regulatory burden**, **time-to-market**, **total cost**.

## Recommendations

| Component | Decision | Rationale |
|---|---|---|
| **Core banking (ledger/product engine)** | **Adopt** (Apache Fineract / Mifos X) | Config-driven breadth; faster compliance; ledger is not our moat. Revisit build only if ledger *is* the thesis. |
| **KYC / KYB / sanctions data** | **Open data** (OpenSanctions) + build orchestration; **paid fallback** (ComplyAdvantage/Alloy/Unit21) | OSS data is a commodity; the agentic reasoning is the moat. Paid consortium data is unavoidable where coverage matters. |
| **Fraud data / consortium** | **Open/in-house** + GNN; **paid fallback** (Sift/Forter/Featurespace) | Network effect; paid consortium data is unavoidable for best coverage. |
| **LLM** | **Self-host open weights** (vLLM/Ollama) + **frontier APIs** (OpenAI/Anthropic/Gemini) via LiteLLM | Avoid lock-in; route cost/quality; residency. Frontier APIs are the unavoidable paid option for top-tier reasoning. |
| **Observability / eval** | **Self-host** Langfuse + Grafana | Data residency; no per-seat cost. |
| **Agent orchestration** | **Build on** LangGraph + Temporal | Frameworks are commodities; our agent graphs + evals are IP. |
| **Identity** | **Adopt** Keycloak or Ory | Don't build an IdP. |
| **Event backbone** | **Adopt** Kafka + Flink | Event-driven from day one; every txn emits an event. |
| **Data platform** | **Adopt** Iceberg/S3 + ClickHouse + dbt + Dagster | Open table formats; time-travel for AML temporal queries. |
| **Document AI** | **Adopt** Docling | Best open parser for statements/KYC/regulatory PDFs. |
| **Feature store / ML serving** | **Adopt** Feast + BentoML/KServe | Online/offline parity; low-latency GNN/GBM serving. |
| **Cloud / infra** | **Adopt** Kubernetes + Terraform | Standard. |

## Unavoidable paid services (kept, clearly scoped)

These have no OSS equivalent at the required quality/coverage and are the only paid dependencies:

| Service | Why unavoidable | Mitigation |
|---|---|---|
| **Frontier LLM APIs** (OpenAI / Anthropic / Google Gemini) | Best reasoning/quality; no OSS model matches frontier capability | Routed via LiteLLM; self-host open weights (vLLM/Ollama) for residency/cost; per-step budgets |
| **KYC/AML/fraud consortium data** (ComplyAdvantage / Alloy / Unit21 / Sift / Forter / Featurespace) | Network-effect coverage no OSS source provides | Abstract behind a data layer; open data (OpenSanctions) + in-house models as fallback |

## Build-vs-adopt for the AI plane

| Build | Adopt |
|---|---|
| Agent graphs (AML, fraud, support) | Foundation models (self-hosted open weights) |
| Eval suites & CI gates | Vector DB (Qdrant), graph DB (Neo4j) |
| Guardrails policy | Guardrail runtime (NeMo), safety model (Llama Guard) |
| Fraud GNN features | Fraud consortium data |
| RAG pipelines | Embedding/rerank models |
| Synthetic data pipelines (AML/fraud regen) | Document AI (Docling) |
| Feature engineering & feature-store tuning | Feature store (Feast), ML serving (BentoML/KServe) |

## Financial model

See `cost_and_roi_summary.md`.
