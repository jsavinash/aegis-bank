# Aegis Bank — AI Implementation (Aegis-IR)

**Status:** implemented · **Scope:** agentic AML investigation & SAR engine (the docs' recommended first build) · **Location:** `polygot-starter-kit/apps/aegis`, `polygot-starter-kit/apps/aegis-mcp`

This document is the AI-focused companion to `aegis-documentation/`. It records the **deep AI feature that was implemented in code** — **Aegis-IR**, the autonomous AML investigation & SAR engine from `aegis-documentation/03_system_and_architecture/03_high_level_design_hld/06_ai_native_reference_architectures.md` (Project A) — and maps every architectural concept in the docs to the concrete module that implements it.

> **Design rule honoured:** the repo is *offline-safe*. Every production AI tool (LangGraph, Temporal, MCP, LlamaIndex, Qdrant, Neo4j, vLLM, NeMo, Langfuse, Ragas) has a deterministic 1:1 stand-in behind the same interface, so `make test` / `make serve` run with **zero external services**. Swap the stand-in for the production backend without changing the graph.

---

## 1. What was built

A LangGraph-shaped **supervisor + specialist** investigation graph that turns an AML alert into a **defensible, citation-grounded SAR narrative** with a **human-in-the-loop approval gate** before any external action (filing).

Pipeline:

```
Alert → EvidenceGatherer → TypologyAnalyst → NetworkAnalyst → NarrativeWriter → QAReviewer → [HITL approval] → file SAR
```

Every step is **checkpointed**, **traced in an audit trail**, **guardrail-checked**, and **grounded** (no claim without a citation). A tagged **eval suite** runs the whole graph in CI and gates on quality.

New/changed files:

| Area | File |
|---|---|
| Typed state | `apps/aegis/src/aegis/agents/state.py` |
| Agent + tool contracts | `apps/aegis/src/aegis/agents/contracts.py` |
| Guardrails (Pillar 7) | `apps/aegis/src/aegis/agents/guardrails.py` |
| Hybrid retrieval + temporal graph + router (Pillars 2/3) | `apps/aegis/src/aegis/agents/retrieval.py` |
| Groundedness verifier | `apps/aegis/src/aegis/agents/citations.py` |
| Fixtures (systems of record) | `apps/aegis/src/aegis/agents/fixtures.py` |
| Specialist nodes | `apps/aegis/src/aegis/agents/nodes.py` |
| Case graph orchestrator (Pillar 4) | `apps/aegis/src/aegis/agents/graph.py` |
| Durable-run stand-in | `apps/aegis/src/aegis/agents/store.py` |
| Eval harness (Pillar 6) | `apps/aegis/src/aegis/agents/eval.py` |
| API endpoints | `apps/aegis/src/aegis/api/investigation.py` |
| MCP tools | `apps/aegis-mcp/src/mcp_aegis/features/tools.py` |
| Tests | `apps/aegis/tests/test_{investigation,guardrails,retrieval,eval}.py`, `apps/aegis-mcp/tests/test_tools.py` |

---

## 2. Architecture

```mermaid
flowchart TD
  subgraph API["FastAPI (apps/aegis)"]
    INV["api/investigation.py<br/>/investigation/*"]
  end
  subgraph GRAPH["CaseGraph (agents/graph.py)"]
    SUP["Supervisor + checkpointing + HITL gate"]
  end
  subgraph NODES["Specialist nodes (agents/nodes.py)"]
    EG["EvidenceGatherer"]
    TA["TypologyAnalyst"]
    NA["NetworkAnalyst"]
    NW["NarrativeWriter (two-pass)"]
    QR["QAReviewer"]
  end
  subgraph PLANE["AI plane stand-ins"]
    GR["GuardrailEngine (fail-closed)"]
    RET["HybridRetriever + GraphStore + Router"]
    VER["GroundednessVerifier"]
    MR["ModelRouter (OSS-first)"]
  end
  INV --> SUP
  SUP --> EG --> TA --> NA --> NW --> QR
  EG --> GR
  NW --> GR
  NW --> VER
  TA --> RET
  NA --> RET
  TA --> MR
  NW --> MR
  QR -->|confidence < threshold| HITL["HITL approval gate"]
  HITL -->|approve| FILE["file SAR (idempotent)"]
```

### Request lifecycle (execution trace)

1. **Alert → Supervisor.** `CaseGraph.run()` (`agents/graph.py:58`) creates the typed `CaseState` and runs nodes in order, checkpointing a deep copy after each (`graph.checkpoints(alert_id)`).
2. **Evidence Gatherer** (`nodes.py:28`) screens the alert via `GuardrailEngine.check_input`, then calls the MCP-style tools `get_transactions/get_kyc/screen_watchlist` — each authorised by `check_tool_call` (least privilege) — and attaches the evidence bundle with citation refs.
3. **Typology Analyst** (`nodes.py:51`) routes the step through `ModelRouter.for_step("reason")`, hybrid-searches the typology corpus, and emits a `Hypothesis{typology, confidence, decisive_refs}`.
4. **Network Analyst** (`nodes.py:103`) asks the `Router` whether the question is a network/temporal one; if so it traverses the temporal `GraphStore` (superseded edges excluded).
5. **Narrative Writer** (`nodes.py:121`) runs **two-pass** structured output (pass 1 tools-on, pass 2 schema-on), builds a `Narrative` with citations, screens output via `check_output`, and verifies **groundedness** — ungrounded claims are dropped.
6. **QA Reviewer** (`nodes.py:165`) scores defensibility; below threshold (or always, because filing is a write action) sets `requires_approval=True` → run pauses at `pending_review`.
7. **HITL.** A human approves; `CaseGraph.resume()` (`graph.py:73`) re-checks the `file_sar` write gate and files with an idempotency key derived from the alert id.
8. **Eval loop.** `POST /investigation/eval` runs the tagged suite through the graph and gates on mean score.

---

## 3. Agent & tool contracts

Encoded in `agents/contracts.py` from `05_agent_contracts_and_tools.md`.

**Agents** (`AGENTS`) — each with role, typed I/O schema, timeout, retry policy, token budget: `evidence`, `typology`, `network`, `narrative`, `qa`.

**Tools** (`TOOLS`) — MCP-style, least-privilege by role, `write` flag drives the approval gate:

| Tool | Roles | Write? |
|---|---|---|
| `get_transactions` | evidence, risk | No |
| `get_kyc` / `screen_watchlist` | evidence | No |
| `query_graph_neighbourhood` | network | No |
| `get_customer_360` | risk | No |
| `search_obligations` | compliance | No |
| `create_case` | evidence, network | **Yes** |
| `file_sar` | narrative | **Yes** |
| `freeze_account` | risk | **Yes** |
| `escalate_to_human` | all | No |

---

## 4. Guardrails (Pillar 7 — deterministic-first, fail-closed)

`agents/guardrails.py` — stand-in for NeMo Guardrails + Llama Guard 4.

- `check_input` (`:48`): blocks prompt-injection and PII (SSN/card patterns).
- `check_output` (`:56`): re-screens model output before it reaches a human/filing.
- `check_tool_call` (`:64`): unknown tool → fail-closed block; role not allowed → block; write tool → `require_approval`.
- Deterministic regex checks run first (microseconds); a pluggable `model_check` hook represents the model-backed classifier and defaults to **fail-closed**.

---

## 5. Retrieval & temporal graph (Pillars 2 & 3)

`agents/retrieval.py` — stand-in for LlamaIndex + Qdrant + Neo4j/Graphiti.

- `HybridRetriever.search` (`:59`): fused dense (char-trigram) + sparse (BM25-ish) retrieval, **skips superseded items**.
- `GraphStore.neighbourhood` (`:80`): N-hop traversal that **excludes `superseded_on` edges** unless the query is as-of before them — the temporal-correctness guarantee (never promote a repealed KYC record).
- `Router.should_use_graph` (`:103`): "router, not rebuild" — network/temporal questions go to the graph, lookups stay on hybrid.

---

## 6. Groundedness (hard gate)

`agents/citations.py` — `GroundednessVerifier.verify` (`:24`) rejects any narrative whose citation refs do not resolve to evidence. This is the cross-cutting rule "grounding as a hard gate, not a hope" from the docs.

---

## 7. Evaluation (Pillar 6 — eval-as-CI)

`agents/eval.py` — stand-in for Ragas + Langfuse.

- `SUITE`: tagged regression cases — `fact`, `multi-hop`, `temporal`, `unanswerable` (`:19` `TaggedCase`).
- `Judge.score` (`:102`): calibrated rubric (typology correctness + groundedness); the unanswerable case rewards *not* fabricating citations.
- `EvalSuite.run` (`:123`) executes the suite through a fresh `CaseGraph`; `EvalSuite.gate` (`:137`) blocks a merge when `mean_score` regresses below threshold (default 0.95).

Current result: **4/4 cases, mean score 1.0, gate passes** (see `POST /investigation/eval`).

---

## 8. API reference

`apps/aegis/src/aegis/api/investigation.py` (mounted in `app.py`).

| Method | Path | Purpose |
|---|---|---|
| `POST` | `/investigation/start` | Run the graph for an alert; returns checkpointed state (`pending_review`) |
| `GET` | `/investigation/{alert_id}` | Fetch current state + audit trail |
| `POST` | `/investigation/{alert_id}/approve` | HITL approval → file SAR (`filed`) |
| `POST` | `/investigation/eval` | Run the tagged eval suite; returns mean score + gate result |

Example:

```bash
curl -s localhost:8000/investigation/start -H 'content-type: application/json' -d '{
  "alert_id":"A-8841","customer_id":"cust-1","amount":18600,
  "signals":{"structuring":1.0,"cash_intensity":0.9}}'

curl -s -X POST localhost:8000/investigation/A-8841/approve
curl -s -X POST localhost:8000/investigation/eval
```

---

## 9. MCP tools

`apps/aegis-mcp/src/mcp_aegis/features/tools.py` — thin, self-contained tool layer (no cross-app import), registered in `register()` (`:108`):

- `investigate_alert(alert)` (`:69`) — deterministic one-shot investigation returning `{typology, confidence, grounded, requires_approval, status}`.
- `approve_investigation(run_id, approved)` (`:101`) — resolves the HITL gate; filing is idempotent per run id.

Plus the existing `fraud_score`, `aml_triage`, `kyc_transition`.

---

## 10. Docs → code traceability

| Doc concept | Implementation |
|---|---|
| Project A — Aegis-IR reference arch | `agents/graph.py`, `agents/nodes.py` |
| `CaseState` typed state | `agents/state.py` |
| Agent contracts (version/timeout/retries/budget) | `agents/contracts.py` `AGENTS` |
| Tool contracts (roles, write) | `agents/contracts.py` `TOOLS` |
| LangGraph `interrupt()` HITL | `CaseGraph.run/resume` + `requires_approval` |
| Temporal durable execution | `agents/store.py` (checkpointer stand-in) |
| Hybrid + GraphRAG + router | `agents/retrieval.py` |
| Temporal validity (`superseded_on`) | `GraphStore.neighbourhood` |
| Two-pass structured output | `NarrativeWriter.run` |
| Citation-required / groundedness | `agents/citations.py` |
| NeMo + Llama Guard rails | `agents/guardrails.py` |
| Model routing (OSS-first, frontier paid) | `strategies/model_router.py` |
| Ragas eval-as-CI + tagged suite | `agents/eval.py` |
| MCP tool governance | `GuardrailEngine.check_tool_call` + `aegis-mcp` |

---

## 11. Run & verify

```bash
cd polygot-starter-kit
uv run pytest                     # 44 passed (incl. new AI tests)
uv run ruff check .               # new files clean
uv run mypy apps/aegis/src/aegis/agents apps/aegis/src/aegis/api/investigation.py  # clean
make run-aegis                    # serve the FastAPI AI plane
make run-mcp                      # serve the MCP tools (stdio)
```

---

## 12. Path to production (swap the stand-ins)

| Stand-in | Production |
|---|---|
| `CaseGraph` pure-Python nodes | LangGraph `StateGraph` + Postgres checkpointer |
| `InvestigationStore` | Temporal workflows (crash-proof, days-long HITL) |
| `HybridRetriever` | LlamaIndex + Qdrant (dense) + BM25 + cross-encoder reranker |
| `GraphStore` | Neo4j + Graphiti (temporal KG) |
| `ModelRouter` table | LiteLLM gateway → vLLM/Ollama (self) + frontier APIs (paid) |
| `GuardrailEngine` regex | NeMo Guardrails + Llama Guard 4 classifier |
| `Judge`/`EvalSuite` | Ragas + Langfuse, pinned bias-controlled LLM-as-judge |
| `fixtures.py` | MCP servers over core ledger, KYC/CIF, sanctions, adverse media, case mgmt |

The graph, contracts, state, and API stay unchanged; only the leaf implementations are replaced.

---

## 13. Full AI feature plane — all 46 use cases

Every AI use case in `aegis-documentation/01-business-and-strategy/14_feature_catalog.md` (§"AI Use Cases (as features)") is implemented as a deterministic, offline-safe handler behind one dispatch API. The catalog (with archetype / autonomy / value / data / reg metadata) is machine-readable in `apps/aegis/src/aegis/ai/registry.py`.

| Domain | Module | Use cases |
|---|---|---|
| Customer service | `ai/servicing.py` | contact_centre, account_card_servicing, agent_assist, voice_banking, complaints, digital_human, financial_coaching |
| Fraud & compliance | `ai/fraud.py` | realtime_fraud, fraud_alert_triage, fraud_confirmation, scam_interception, aml_monitoring, aml_investigation, sar_narrative |
| Compliance | `ai/compliance.py` | kyc_cdd, sanctions_screening, regulatory_reporting, regulatory_change (Lexicon), disputes_chargeback, agentic_bi |
| Lending | `ai/lending.py` | loan_origination, credit_underwriting, income_verification, alt_data_scoring, collections, sme_creditworthiness |
| Wealth | `ai/wealth.py` | rm_copilot, robo_rebalance, financial_planning, tax_loss_harvesting, market_scenario |
| Payments | `ai/payments.py` | payment_initiation, treasury_monitoring, reconciliation, payment_repair, trade_doc_exam, cashflow_forecast |
| Ops & cyber | `ai/ops.py` | dev_augmentation, cyber_triage, knowledge_search, internal_audit, doc_vision_extraction |
| Markets / IB | `ai/markets.py` | research_automation, pitchbook, trading_ops_exception, enterprise_risk |

**Dispatch API** (`ai/router.py`, mounted in `app.py`):

| Method | Path | Purpose |
|---|---|---|
| `GET` | `/ai/features` | list all 46 features + governance metadata |
| `GET` | `/ai/features/{key}` | one feature |
| `POST` | `/ai/{key}` | run a feature handler on `{ "payload": {...} }` |

Example: `curl -X POST localhost:8000/ai/aml_investigation -d '{"payload":{"customer_id":"cust-1","signals":{"structuring":1.0}}}'`.

A completeness test (`test_ai_features.py`) asserts **46 features, every key has a handler, and every domain dispatches**.

---

## 14. Production adapter layer (pending items now implemented)

Every previously-pending pillar now has a real, testable module with an offline-safe default and a production adapter behind a protocol. Swap the default for the adapter via the factory/config; the graph and API are unchanged.

| Pending item | Module | Offline default | Production adapter |
|---|---|---|---|
| Inference (Pillar 5) | `ai/inference.py` | `MockLLM` (deterministic, schema-valid) | `OllamaLLM`, `VLLMLLM`, `LiteLLMLLM` |
| Training + registry (Pillar 1) | `ai/training.py` | `LogisticModel.fit` (real gradient descent) | PyTorch/HF/Unsloth + MLflow |
| Retrieval backends (Pillars 2/3) | `ai/backends.py` | `InMemoryVectorStore`, `InMemoryGraph`, `InMemoryDocParser` | `QdrantVectorStore`, `Neo4jGraph`, `DoclingParser` |
| Observability (Pillar 6) | `ai/observability.py` | `InMemoryTracer` | `LangfuseTracer`, `OTelTracer` |
| Integrations | `ai/integrations.py` | `MockCoreBanking`, `MockIdentity`, `MockAuthorizer`, `EnvSecretStore`, `OpenSanctionsProvider` | `FineractClient`, `KeycloakIdentity`/`OryIdentity`, `OPAAuthorizer`, `VaultSecretStore`, `PaidKycProvider` |
| Sentinel-RT (Arch B) | `ai/sentinel.py` | deterministic hot + warm path | GNN hot path + LangGraph warm path |
| Lexicon (Arch C) | `ai/lexicon.py` | temporal obligation/control KG | Neo4j/Graphiti temporal KG |
| Data ingestion | `data-platform/.../ingest.py` | `InMemorySource`/`InMemorySink` + `FeatureStoreAdapter` | `KafkaSource`, `IcebergSink`, Feast |
| Eval-as-CI | `aegis/eval_gate.py` + `make eval` + CI | tagged suite gate (mean ≥ 0.95) | Ragas + Langfuse |

New dispatch keys (beyond the 46): `fraud_hot_path`, `fraud_warm_path`, `lexicon_map`.

**CI:** `.github/workflows/ci.yml` now runs `uv run python -m aegis.eval_gate` after pytest, so a quality regression blocks the merge.

---

*End of AI implementation guide.*