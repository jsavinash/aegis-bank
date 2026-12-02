# Aegis Bank — High-Level Design (HLD)

**Version:** 1.0 · **Date:** 02 Dec 2026 · **Status:** as-built + target · **Owner:** AI Solutions Architect

This is the root-level **High-Level Design** for the complete Aegis Bank project. It is the single component/topology view that ties together the formal documentation set (`aegis-documentation/`) and the runnable monorepo (`polygot-starter-kit/`). For the AI feature deep-dive, see [`AI_IMPLEMENTATION.md`](./AI_IMPLEMENTATION.md).

> **Precedence:** when this HLD conflicts with the formal set, `aegis-documentation/03_system_and_architecture/02_tech_choices_and_adrs/decision-log.md` + ADRs win, then `03_high_level_design_hld/01_end_to_end_system_architecture.md`, then this document.

---

## 1. Purpose & scope

Aegis is an **AI-first retail digital bank + AI-native risk/compliance plane** (~485 features, 37 domains). The architecture separates a **bought transactional core** from a **built AI/risk plane**, joined by an **event backbone**.

- **In scope:** channels, edge/identity, BFF, core banking (adopted), 27 Java domain microservices, event backbone, AI platform, AI risk plane, data platform, observability, security/compliance.
- **Out of scope:** physical branches, proprietary payment scheme, building a core ledger from scratch.

---

## 2. Architecture principles

1. **AI is first-class** — the AI/risk plane is a peer of the transactional core, not an add-on.
2. **Event-driven** — core and services emit events; AI/risk and data consume them.
3. **Deterministic-first, AI-second** — money math, authorization, and compliance rules are code; the model explains ambiguity and handles language, never invents numbers.
4. **Fail-closed guardrails** — safety over availability for AI actions.
5. **Human accountability designed in** — high-consequence actions require sign-off with a full audit trail.
6. **Adopt the core, build the moat** — ledger/product engine adopted (Fineract/Mifos); AI/risk built.
7. **Offline-safe / OSS-first** — every external AI tool has a deterministic 1:1 stand-in; paid only where OSS can't match (frontier LLMs, consortium data).
8. **Audit-ready** — every action produces an immutable audit event.

---

## 3. System context

```mermaid
flowchart LR
  U[Customer / Analyst / Ops] --> CH[Channels]
  CH --> EDGE[Edge & Identity]
  EDGE --> AEGIS[Aegis Bank Platform]
  AEGIS --> CORE[Core Banking (adopted)]
  AEGIS --> KAFKA[(Event Backbone)]
  AEGIS --> AIP[AI / Risk Plane]
  AIP --> LLM[LLM: self-host vLLM/Ollama + frontier via LiteLLM]
  AIP --> DATA[(Data Platform)]
  AEGIS --> AUDIT[(Immutable Audit)]
  REG[Regulators / Examiners] -. read-only .-> AUDIT
```

---

## 4. High-level topology

```mermaid
flowchart TD
  subgraph CH[Channels]
    Mob[Mobile - React Native]
    Web[Web - Next.js / Astro]
    Voice[Voice / WhatsApp]
    Ops[Ops Console - React]
  end
  subgraph EDGE[Edge & Identity]
    GW[APISIX + WAF]
    ID[Keycloak / Ory - passkeys + MFA]
    BFF[GraphQL / REST BFF - Hono/tRPC]
  end
  subgraph CORE[Core Banking - adopted]
    LEDGER[Real-time Ledger]
    PRODUCTS[Product Engine]
    CIF[Customer Info File]
  end
  subgraph SVC[Domain Services - Java Spring Boot x27]
    PAY[Payments] 
    CARD[Cards]
    LEND[Lending / Credit]
    WALLET[Wallets]
    WEALTH[Wealth / Private Banking]
    BIZ[Business / Merchant / Treasury]
    OPEN[Open Banking]
    SEC[S Security / Fraud]
    MORE[+ 18 more domains]
  end
  subgraph BUS[Event Backbone]
    KAFKA[Kafka + Flink]
  end
  subgraph AI[AI Platform - Python]
    LG[LangGraph Agents]
    RAG[LlamaIndex RAG]
    VEC[(Qdrant)]
    GRAPH[(Neo4j)]
    VLLM[vLLM / Ollama + LiteLLM]
  end
  subgraph RISK[AI Risk Plane - Python]
    FRAUD[Real-time Fraud]
    AML[Aegis-IR AML Investigation]
    GUARD[NeMo + Llama Guard]
  end
  subgraph DATA[Data Platform]
    ICE[(Iceberg / S3)]
    OLAP[(ClickHouse)]
    FEAT[Feast Feature Store]
  end
  subgraph OBS[Observability & Eval]
    LF[Langfuse + OTel]
    AUDIT[(Audit Log)]
    EVAL[Ragas Eval + CI Gate]
  end
  CH --> GW --> ID --> BFF
  BFF --> CORE
  BFF --> SVC
  BFF --> AI
  CORE --> KAFKA
  SVC --> KAFKA
  KAFKA --> RISK
  KAFKA --> DATA
  AI --> RAG --> VEC & GRAPH
  AI --> VLLM
  RISK --> GUARD
  BFF --> GUARD
  RISK --> AUDIT
  AI --> LF
  EVAL --> LF
```

---

## 5. Component catalog

| Layer | Component | Responsibility | Stack (as-built) |
|---|---|---|---|
| **Channels** | Mobile, Web, Voice, Ops Console | Customer & employee interfaces; WCAG 2.2 AA | React Native, Next.js/Astro, React |
| **Edge** | API gateway + WAF | TLS, rate limiting, schema validation, bot defense, AI plugins | APISIX + Coraza/ModSecurity |
| **Identity** | CIAM | Authn, passkeys/FIDO2, risk-adaptive MFA, step-up | Keycloak / Ory |
| **BFF** | Backend-for-frontend | Session validation, aggregation, channel shaping | Hono + tRPC (TS) |
| **Core** | Ledger, Product Engine, CIF | Double-entry ledger, config-driven products, customer master | Apache Fineract / Mifos X (adopted) |
| **Domain services** | 27 Java microservices | Transactional workflows, idempotent writes | Spring Boot (Gradle) |
| **Event backbone** | Kafka + Flink | Durable events, stream processing, outbox | Kafka + Flink |
| **AI platform** | Agents, RAG, inference | Agent orchestration, retrieval, inference | LangGraph, LlamaIndex, Qdrant, Neo4j, vLLM/Ollama, LiteLLM |
| **AI risk** | Fraud, AML, Guard | Real-time fraud, agentic AML, guardrails | Python (see §8) |
| **Data platform** | Lakehouse, OLAP, features | History, analytics, reconciliation, features | Iceberg/S3, ClickHouse, Feast, dbt, Dagster |
| **Observability** | Tracing, eval, audit | Traces, metrics, eval gates, immutable audit | Langfuse, OTel, Grafana, Ragas |

### 5.1 Domain microservices (27, `apps/micro-services/`)
`accounts, api-gateway, billpay, business, cards, credit, digitalassets, documents, emerging, inclusion, insights, insurance, kids, lending, merchant, notifications, openbanking, payments, privatebanking, rewards, security, specialty, superapp, sustainability, treasury, wallets, wealth`.

Each has a matching Kubernetes manifest in `infra/k8s/services/`.

---

## 6. Polyglot monorepo layout (`polygot-starter-kit/`)

One Nx task graph over **Bun/TypeScript + uv/Python + Gradle/Java**.

```
apps/
  aegis/            Python (FastAPI) — AI risk & compliance plane  [Aegis-IR]
  aegis-mcp/        Python — MCP tools (fraud/aml/kyc/investigation)
  data-platform/    Python — pipelines + in-memory feature store
  api/              TypeScript — Hono + tRPC BFF
  web/              TypeScript — Astro/Next.js web banking
  app/              TypeScript — React app
  mobile/           React Native mobile
  ops-console/      React ops console
  email/            TypeScript email service
  micro-services/   Java (Spring Boot) — 27 domain services
libs/
  contracts/        OpenAPI + AsyncAPI contracts
  mcp-core/         Python MCP core
  shared/           Python + Java shared models
packages/
  core/ ui/ ws-protocol/   TypeScript shared packages
platforms/
  spring-boot/      Gradle build logic + Spring Boot platform
infra/
  main.tf           Terraform
  k8s/              Kubernetes manifests (namespace, gateway, ingress, services/*)
db/                 Drizzle schema + migrations + seed (Postgres)
```

**Build/run:** `make bootstrap`, `make dev`, `make ci`; per-service `make run-aegis`, `make run-mcp`, `make run-data`, `make run-java`.

---

## 7. Key data flows

### 7.1 Payment
1. Customer initiates payment (mobile).
2. BFF validates session (passkey) → Payments service (Java).
3. Fraud scorer (GNN/GBM) scores in **<150ms** (hot path, no LLM).
4. Clear → core ledger posts → event to Kafka.
5. Ambiguous (~1–5%) → warm-path LangGraph agent produces a structured verdict → HITL if needed.
6. Every step → Langfuse trace + audit event.

### 7.2 Onboarding (KYC)
1. Customer submits ID + liveness (mobile).
2. BFF → Core CIF creates draft; KYC service runs sanctions/PEP/identity checks.
3. AI Risk AML screens; Guard blocks injection/PII leakage.
4. Verified → account activated; audit event written.

### 7.3 AML investigation (Aegis-IR, implemented)
1. Kafka emits a transaction-monitoring alert.
2. `CaseGraph` (LangGraph-shaped) runs Evidence → Typology → Network → Narrative → QA.
3. QA confidence `< 0.85` (or any write action) → HITL `interrupt()`.
4. Analyst approves → SAR filed (idempotent); every step audited + checkpointed.
5. Eval suite scores the run; regressions block CI.

### 7.4 Assistant / servicing
1. Customer asks the assistant (chat/voice).
2. BFF → AI Platform agent plans, calls **scoped MCP tools** (least privilege).
3. Guard checks input/output/tool calls; high-value actions require step-up + HITL.
4. Resolved or escalated to a human with full context.

---

## 8. AI plane deep-dive (Aegis-IR)

Implemented in `apps/aegis/src/aegis/agents/`. Full detail in [`AI_IMPLEMENTATION.md`](./AI_IMPLEMENTATION.md).

| Concern | Module |
|---|---|
| Typed `CaseState` | `agents/state.py` |
| Agent + tool contracts | `agents/contracts.py` |
| Guardrails (fail-closed) | `agents/guardrails.py` |
| Hybrid retrieval + temporal graph + router | `agents/retrieval.py` |
| Groundedness gate | `agents/citations.py` |
| Specialist nodes | `agents/nodes.py` |
| Case graph + HITL | `agents/graph.py` |
| Durable-run stand-in | `agents/store.py` |
| Eval harness | `agents/eval.py` |
| API | `api/investigation.py` |
| MCP tools | `apps/aegis-mcp/.../tools.py` |

---

## 9. Data architecture

| Store | Role | Notes |
|---|---|---|
| **PostgreSQL 16 + pgvector** | System of record for ledger/audit + small vectors | Transactional JOINs; one DB |
| **Qdrant** | Vector DB at scale | Tenant-filtered recall (pgvector HNSW collapses on selective filters) |
| **Neo4j + Graphiti** | Temporal knowledge graph | `superseded_on` edges for regulatory/AML correctness |
| **Kafka + Flink** | Event backbone | Event-time correctness, exactly-once |
| **Iceberg on S3** | Lakehouse | Time-travel for AML temporal queries |
| **ClickHouse** | Real-time OLAP | Analytics over txn events |
| **Feast / Redis** | Feature store | Online/offline parity (no train/serve skew) |
| **Redis** | Cache / rate-limit / sessions | `docker-compose` baseline |

Schema/migrations/seed live in `db/` (Drizzle, `customers` table initial).

---

## 10. Deployment topology

- **Compute:** Kubernetes + Karpenter (GPU node pools for vLLM); serverless for spiky warm path.
- **IaC:** Terraform (`infra/main.tf`).
- **GitOps/CD:** Argo CD + GitHub Actions; eval-gated merges.
- **Mesh:** Istio/Linkerd (mTLS, canary traffic split).
- **Local:** `docker-compose` (Redis) + `kind` (`make k8s-deploy`); manifests in `infra/k8s/`.
- **Environments:** dev → staging → prod, all IaC-defined; secrets via Vault + GitHub OIDC (no long-lived keys).

---

## 11. Security & compliance

- **Guardrails:** NeMo + Llama Guard, fail-closed, deterministic-first (`agents/guardrails.py`).
- **Authz:** OPA/Cedar externalized policy; least-privilege, task-scoped MCP credentials.
- **Secrets:** HashiCorp Vault (dynamic, HSM-backed).
- **KYC/AML/fraud data:** OpenSanctions + in-house (open) with paid consortium fallback.
- **Audit:** immutable `audit_events` with model/prompt/tool versions + human approver.
- **Privacy:** GDPR/CCPA consent + DSAR automation; PII redaction before logging.
- **Accessibility:** WCAG 2.2 AA in CI (axe-core) + manual screen-reader testing.

---

## 12. Observability & evaluation

- **Tracing:** OpenTelemetry → Grafana (Tempo/Loki/Prometheus); Langfuse for LLM spans.
- **Eval:** Ragas as CI gate + calibrated, pinned LLM-as-judge; tagged regression suite (fact/multi-hop/temporal/unanswerable).
- **AIOps:** Grafana ML for drift/latency anomalies; champion/challenger + shadow scoring.
- **SLOs:** 99.95% uptime; <150ms fraud decisions; RUM via Grafana Faro.

---

## 13. Environments & CI/CD

- **CI:** GitHub Actions — `nx affected -t build test lint`, `uv run ruff/mypy/pytest`, `./gradlew build`, eval gate.
- **CD:** Argo CD (declarative, rollback); OIDC → cloud.
- **Quality gates:** eval regression + WCAG + SAST/DAST + `pip-audit`.

---

## 14. Non-functional targets

| NFR | Target |
|---|---|
| Availability | 99.95% |
| Fraud decision latency | < 150 ms (hot path, no LLM) |
| Warm-path agent latency | seconds (async, hard budget) |
| Scale | 10k+ TPS at P3 |
| Accessibility | WCAG 2.2 AA (EAA legal) |
| Data residency | Self-host Langfuse/Qdrant/Neo4j/vLLM in-VPC |
| Audit | Immutable, reconstructable end-to-end |

---

## 15. Feature-type → component traceability

| Type | Count | Primary component |
|---|---|---|
| CORE | 32 | Core Banking + Accounts |
| PAY | 42 | Payments service |
| CARD | 29 | Cards service |
| LEND | 32 | Lending/Credit |
| WEALTH | 43 | Wealth + AI/Data |
| BIZ | 57 | Business/Merchant/Treasury |
| SEC | 32 | Fraud + Identity |
| AI | 44 | AI Platform |
| DATA | 45 | Data Platform |
| OPEN | 7 | Open Banking |
| LIFE | 39 | Lifestyle/Channels |
| ESG | 16 | Sustainability |
| COMP | 25 | Compliance (AML) |
| ACC | 12 | Channels (WCAG 2.2 AA) |
| PLAT | 25 | Platform/Data/Infra |

Full mapping: `aegis-documentation/03_system_and_architecture/01_requirements_and_capacity_estimation/06_feature_traceability.md`.

---

## 16. Related documents

- **Formal set:** `aegis-documentation/` (README.md is the index).
- **AI feature deep-dive:** `AI_IMPLEMENTATION.md`.
- **Source-of-truth:** ADRs + `decision-log.md` → `01_end_to_end_system_architecture.md` → this HLD.

---

*End of High-Level Design.*