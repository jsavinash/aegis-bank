# Missing Pieces — Aegis Bank (Docs vs Code Gap)

**Version:** 1.0 · **Date:** 02 Dec 2026 · **Purpose:** the definitive list of what is still missing to take Aegis from an AI-scaffolded repo to a production bank.

**One-line summary:** the AI *brain* is scaffolded end-to-end (Aegis-IR + all 46 AI features + production adapters), but the *body* — identity, persistence, core banking, events, real models, infrastructure, and governance — is largely absent.

Severity: **P0** = blocking/safety-critical · **P1** = required for production · **P2** = scale/hardening.

---

## 1. AI/ML model layer — P0
| Missing | Evidence |
|---|---|
| ✅ **Trained model serving** — DONE | `ai/serving.py`: `ModelServer` trains/versions/serves real `LogisticModel`s (default fraud model pre-trained); `ModelScorer(served=...)` uses the served model; `api/models.py` exposes `/models`, `/models/train`, `/models/predict`; tests in `test_models.py` |
| ✅ **Inference serving (Ollama/vLLM/LiteLLM)** — DONE | `ai/inference.py`: real HTTP clients (`/api/generate`, `/v1/completions`, `/v1/chat/completions`) + `RouterLLM` + `complete_json`; `MockLLM` offline default; tests use a local stub server (`test_inference.py`) |
| Training pipeline (PyTorch/HF/Unsloth) | no training code, no GPU, no data |
| Feature store at scale (Feast) + registry→serving | only in-memory `FeatureStore` |
| Drift detection, champion/challenger, shadow scoring | none |

## 2. Data & ingestion — P0
| Missing | Evidence |
|---|---|
| Kafka + Flink event backbone | `ingest.py` has `KafkaSource` stub only |
| Lakehouse/OLAP (Iceberg, ClickHouse), dbt/Dagster | no pipelines |
| **DB schema** ✅ — DONE | `db/schema.ts` now defines customers, accounts, transactions, alerts, cases, case_events, audit_events, obligations, controls, model_registry, feature_values, eval_runs (enums, FKs, indexes); typechecks with `tsc` |
| Vector/graph data (pgvector, Qdrant, Neo4j) | in-memory stand-ins only |
| Document pipeline (Docling) | stub parser |

## 3. Agent orchestration/runtime — P1
| Missing | Evidence |
|---|---|
| ✅ **Durable execution (LangGraph/Temporal stand-in)** — DONE | `agents/durable.py`: `CheckpointStore` (InMemory default + Postgres swap), `DurableRunner` with per-step checkpoints, retries, and crash-resume; `CaseGraph` exposes `nodes`/`record_node`/`finish`; tests in `test_durable.py` |
| LangGraph `StateGraph` + Postgres checkpointer | `CaseGraph` is pure Python (swap `DurableRunner` store for Postgres/Temporal) |
| Temporal durable execution (days-long HITL, retries) | `store.py` is in-memory (durable runner adds retries/resume) |
| ✅ **Multi-agent supervisor (B/C)** — DONE | `agents/supervisor.py`: `Supervisor` plans a goal, dispatches to specialist `Agent`s (research/analyst/writer), aggregates results; `api/supervisor.py` exposes `/supervisor/agents`, `/supervisor/run`; tests in `test_supervisor.py` |

## 4. Retrieval/knowledge — P1
| Missing | Evidence |
|---|---|
| Real embeddings + cross-encoder reranker | trigram + BM25 in-memory |
| Temporal KG (Graphiti/Neo4j) | `GraphStore` in-memory |

## 5. AI security / guardrails — P1
| Missing | Evidence |
|---|---|
| ✅ **Model-backed guardrails (NeMo/Llama Guard)** — DONE | `ai/guardrail_models.py`: `MockGuardrailClassifier` (offline) + real `LlamaGuardClassifier` HTTP client; `build_guardrail_engine()` wires the classifier into `GuardrailEngine.check_input` (fail-closed); tests in `test_guardrail_models.py` |
| ✅ **Authn/Authz on the API** — DONE | `security/auth.py`: pluggable bearer auth (fail-closed when `auth_mode="enforce"`), role-gated writes (`supervisor`) on investigation approve + case transition; `StaticKeyAuth`→`KeycloakAuth` swap point; tests in `test_auth.py` |
| Tenant isolation enforcement | none |
| Secrets management (Vault) | `EnvSecretStore` only |

## 6. Observability / eval — P1
| Missing | Evidence |
|---|---|
| ✅ **Langfuse / OTel export** — DONE | `ai/observability.py`: real `LangfuseTracer` (ingestion API, basic auth) + `OTelTracer` (OTLP/HTTP JSON) HTTP clients; `InMemoryTracer` offline default; tests use a local stub server (`test_observability.py`) |
| Ragas + versioned eval datasets + online eval | `EvalSuite` gate only |
| ✅ **Immutable audit store** — DONE | `agents/audit.py`: append-only `AuditSink` (no update/delete), `InMemoryAuditSink` default + `PostgresAuditSink` swap; wired into `CaseGraph` (node/paused/filed events) + `GET /investigation/{id}/audit`; tests in `test_audit.py` |

## 7. API / contracts — P1
| Missing | Evidence |
|---|---|
| ✅ **Contracts generated from routers** — DONE | `make contracts` dumps `create_app().openapi()` to `libs/contracts/openapi.generated.json`; `test_contracts.py` asserts the spec exposes `/ai/{key}`, `/investigation/start`, `/core/ledger`, `/models`, `/supervisor/run` |
| ✅ **Versioning, pagination, idempotency, error envelope** — DONE | error envelope for `HTTPException`+`RequestValidationError` (`app.py`); `Idempotency-Key` dependency (409 on duplicate) on ledger/investigation; `paginate()` envelope on list endpoints; tests in `test_contracts.py` |

## 8. Domain microservices (27) — P1
| Missing | Evidence |
|---|---|
| Real domain logic + persistence + inter-service contracts | minimal Spring Boot skeletons (e.g. payments controller/service/test only) |

## 9. Channels / BFF / UX — P2
| Missing | Evidence |
|---|---|
| Web/mobile/ops/email depth | `apps/web` one Astro page; `apps/api` minimal Hono/tRPC; others shells |
| WCAG 2.2 AA tests, step-up UX | none |

## 10. Identity / authn / authz — P0
| Missing | Evidence |
|---|---|
| Keycloak/Ory, passkeys, MFA, step-up | `MockIdentity` only |
| OPA/Cedar policy | `MockAuthorizer` only |

## 11. Core banking — P0
| Missing | Evidence |
|---|---|
| ✅ **Core banking ledger integration** — DONE | `ai/integrations.py`: `MockCoreBanking` real double-entry (credit/debit, balances, entries) + `FineractClient.build_payload` (testable) / `post_ledger` swap; `api/core.py` exposes `POST /core/ledger`, `GET /core/balance/{id}`, `GET /core/entries`; tests in `test_core.py` |

## 12. Event backbone — P1
| Missing | Evidence |
|---|---|
| ✅ **Event backbone + outbox** — DONE | `events/bus.py`: `EventBus` protocol, `InMemoryEventBus` (topics + subscribers) default, `KafkaEventBus` swap, `Outbox` for at-least-once; ledger publishes `ledger.posted`; tests in `test_events.py` |

## 13. Infra / CI-CD / DR — P1
| Missing | Evidence |
|---|---|
| Terraform depth, Helm/Argo CD, mesh, multi-env | `infra/main.tf` 30 lines; k8s manifests only |
| DR/backup/restore, GPU autoscaling, capacity | none |
| SAST/DAST, SBOM, image signing, canary | CI runs build/test/lint + eval gate only |

## 14. Testing / quality — P1
| Missing | Evidence |
|---|---|
| Integration/contract/load/soak tests | 13 unit test files |
| WCAG, chaos/DR, model-eval datasets | none |

## 15. Compliance / regulatory ops — P1
| Missing | Evidence |
|---|---|
| Case/audit persistence, examiner evidence pack | handlers only |
| Retention/legal-hold, DSAR automation | none |

## 16. Documentation — P2
| Missing | Evidence |
|---|---|
| API reference from code, runbooks, DR runbook | strategy/HLD/AI docs strong; ops docs absent |
| Data dictionary, model cards, threat model, capacity model | none |

## 17. Cost / capacity / org — P2
| Missing | Evidence |
|---|---|
| ✅ **Token/GPU cost controls** — DONE | `ai/budget.py`: `TokenBudget` (hard limit, fail-closed `BudgetExceeded`); `RouterLLM(budget=...)` charges each completion; test in `test_inference.py` |
| Chargeback, SLO dashboards | none |
| Ownership/RACI, model-risk governance, AI incident process | none |

---

## Build order (highest leverage first)
1. **Auth + audit + DB schema** (P0) — nothing is safe or persistent without these.
2. **Core banking + event backbone integration** (P0) — connect the AI plane to real data.
3. **Real inference + LangGraph/Temporal** (P0/P1) — replace heuristics.
4. **Data ingestion (Kafka→Feast→Iceberg) + Qdrant/Neo4j** (P1).
5. **Guardrail models + Langfuse/Ragas + CI security gates** (P1).
6. **Domain service logic + channels/BFF + infra (Terraform/Argo/DR)** (P1/P2).

---

## What is already done (for contrast)
- Aegis-IR agentic AML (graph, contracts, guardrails, retrieval, groundedness, HITL, eval).
- All **46 AI features** as detailed handlers behind `POST /ai/{key}` + catalog.
- Production adapter layer: inference, training, retrieval backends, observability, integrations, Sentinel-RT (B), Lexicon (C), data ingestion, CI eval gate.
- 69 tests passing; ruff/mypy clean; root docs (HLD, AI_IMPLEMENTATION, plain-English guides).

*End of missing-pieces report.*