# Codebase Mapping (tech stack)

Maps the **`apps/aegis`** Python package (the AI risk & compliance plane) to the 7 AI pillars (`../../03_system_and_architecture/02_tech_choices_and_adrs/04_ai_stack_pillars.md`). The current implementation is **pure-Python, deterministic, and offline-safe** (rules-based scorers + FastAPI), so `make test` and `make serve` run with zero external services; each module is a **1:1 drop-in** for its production tool.

## Module → layer → production drop-in

| Module (`apps/aegis/src/aegis/`) | Role | Repo today (offline-safe) | Production tool (drop-in) |
|---|---|---|---|
| `models/value_objects.py` | Money & risk value objects | `Money` (ISO-4217, non-negative), `RiskScore` (level banding) | same (domain core) |
| `models/enums.py` | Domain enumerations | `RiskLevel`, `CaseStatus`, `Verdict`, `KycStatus`, `AmlRisk` | same |
| `models/entities.py` | Case/customer/account entities | `Case` (state machine), `Customer`, `Account`, `Transaction` | + Postgres-backed entities |
| `strategies/risk_strategy.py` | Real-time scoring | `RulesScorer` (deterministic), `ModelScorer` (delegates) | GNN/GBM model (PyTorch) + Feast features |
| `strategies/model_router.py` | LLM routing tiers | `ModelRouter` (fast/balanced/reasoning) | LiteLLM gateway + vLLM/Ollama |
| `services/fraud_service.py` | Fraud score + decision | `score()` + `decide()` (approve/step-up/decline) | + GNN hot path (<150ms) |
| `services/aml_service.py` | AML monitoring & triage | rules score + `triage()` → escalate/step-up/approve | + GraphRAG investigation (Aegis-IR) |
| `services/kyc_service.py` | KYC/KYB workflow | `KycCase` state machine (pending→review→verified/rejected) | + Docling + sanctions/PEP screening |
| `services/case_service.py` | Case management | per-case `asyncio.Lock` + `Case` transitions | + Temporal durable workflows |
| `api/{fraud,aml,cases,kyc}.py` | HTTP surface | FastAPI routers | + APISIX/WAF + GraphQL BFF |
| `exceptions/base.py` | Typed errors | `AegisError`, `InvalidTransition`, `CaseNotFound`, `GuardrailError` | same |
| `app.py` | App factory | `create_app()` mounts routers + `/health` | + authN/authZ (Keycloak/Ory) |

## Pillar → code → dependency

| Pillar | Code | Dependency |
|---|---|---|
| 1 Foundation/training | `strategies/risk_strategy.py` | (rules today; `torch`/`transformers`/`peft` when training) |
| 2 Data/embeddings | `models/entities.py` | (in-memory today; `docling`, `qdrant-client` for scale) |
| 3 Orchestration/RAG | `services/case_service.py` | (asyncio today; `llama-index*` for RAG) |
| 4 Agentic/workflows | `services/*.py` | (in-process today; `langgraph`, `temporalio`, `mcp` for durability) |
| 5 Inference/serving | `strategies/model_router.py` | (deterministic today; `ollama`, `openai`/vLLM) |
| 6 Observability/eval | `app.py` (`/health`) | (basic today; `langfuse`, `ragas`) |
| 7 Guardrails | `exceptions/base.py` (`GuardrailError`) | (typed guards today; `nemoguardrails`) |

## What is NOT yet in this repo (build next)

The `aegis` package is the **AI risk & compliance plane**. The full bank (per `../../01-business-and-strategy/13_high_level_solution_overview.md` and `../../03_system_and_architecture/02_tech_choices_and_adrs/03_ai_first_tech_stack_recommendation.md`) additionally needs:

- **Core banking** (adopt: Apache Fineract/Mifos X, or build on an event-sourced ledger) — *27 Java domain microservices exist; ledger is still to adopt/build.*
- **Event backbone** (Kafka + Flink)
- **Identity/edge** (Keycloak/Ory passkeys, APISIX + WAF)
- **Channels** (React Native/Flutter + Next.js) — *scaffolds exist in `apps/web`, `apps/app`, `apps/mobile`.*
- **Event backbone / persistence** — *abstractions + in-memory drop-ins exist in the API Gateway (`EventBus`, `Persistence`); swap for Kafka/Postgres.*
- **Data platform** (Iceberg + ClickHouse + dbt + Dagster) — *partial: `apps/data-platform` has pipeline + feature store.*
- **Infra** (Terraform, Kubernetes, ArgoCD) — *`infra/main.tf` present; API Gateway has proxy/auth/rate-limit/Actuator; full IaC to build.*

See the phased plan in `../../03_system_and_architecture/02_tech_choices_and_adrs/03_ai_first_tech_stack_recommendation.md` §7 for the build order (P0 → P4).