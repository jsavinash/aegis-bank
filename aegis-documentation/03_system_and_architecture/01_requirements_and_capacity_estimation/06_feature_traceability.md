# Feature Traceability — Architecture Coverage

**Version:** 1.1 · **Date:** 25 Nov 2026 · **Companion to:** [14_feature_catalog.md](../../01-business-and-strategy/14_feature_catalog.md) (canonical combined catalog)

This document closes the gap between the **full feature catalog** (~485 features, 37 sections) and the **system architecture**. The catalog itself lives in `../../01-business-and-strategy/14_feature_catalog.md`; here we trace every feature **domain** to the architectural components, services, and data stores that implement it.

> The architecture folder previously covered only 8 high-level FRs (`02_functional_requirements_demand_supply.md`). This traceability extends that to the full catalog.

## Traceability matrix (37 domains → architecture)

| § | Feature domain | Implementing component(s) | Data / store | API surface |
|---|---|---|---|---|
| 1 | Accounts & Deposits | Core banking (bought) + Accounts service (Java) | Postgres (ledger) | REST `/accounts` |
| 2 | Payments & Transfers | Payments service (Java) + Flink | Kafka, Postgres | REST `/payments` |
| 3 | Cards | Cards service (Java) + tokenisation vault | Postgres, Redis | REST `/cards` |
| 4 | Bill Pay | Payments + Bill Pay service | Postgres | REST `/bills` |
| 5 | Lending & Credit | Lending service (Java) | Postgres | REST `/loans` |
| 6 | Savings, Wealth & Investing | Wealth service (Java) | Postgres | REST `/goals`, `/portfolios` |
| 7 | Money Management & Insights | Insights service (Java) | Postgres | REST `/budgets`, `/transactions` |
| 8 | Credit & Financial Health | Credit service (Java) | Postgres | REST `/credit/profiles` |
| 9 | Security & Fraud | Security service (Java) | Postgres | REST `/devices`, `/alerts` |
| 10 | Customer Service & AI | aegis AI plane (FastAPI) | Postgres | REST `/fraud`, `/aml`, `/cases`, `/kyc` |
| 11 | Business & Commercial Banking | Business service (TS UI + Python automation) | Postgres | REST `/business` |
| 12 | Treasury & Cash Management | Treasury service (Java) | Postgres | REST `/treasury/positions` |
| 13 | Private Banking & Wealth | Private Banking service (Java) | Postgres | REST `/mandates` |
| 14 | Kids, Teens & Family | Kids service (Java) | Postgres | REST `/child-accounts` |
| 15 | Open Banking & Ecosystem | Open Banking service (Java) | Postgres | REST `/consents` |
| 16 | Super-App & Lifestyle | Super-App service (Java) | Postgres | REST `/offers` |
| 17 | Sustainability / Green | Sustainability service (Java) | Postgres | REST `/carbon` |
| 18 | Digital Assets & Stablecoins | Digital Assets service (Java) | Postgres | REST `/custody` |
| 19 | Rewards & Loyalty | Rewards service (Java) | Postgres | REST `/rewards` |
| 20 | Insurance & Protection | Insurance service (Java) | Postgres | REST `/policies` |
| 21 | Accessibility & Inclusion | Channels (RN/Next.js) + axe-core CI | — | UI (WCAG 2.2 AA) |
| 22 | Compliance, Risk & Regulatory | aegis AI plane (KYC/AML/cases) | Postgres | REST `/kyc`, `/aml`, `/cases` |
| 23 | Platform, Data & AI Infra | API Gateway (proxy/auth/rate-limit) + Data (pipeline/feature store) | Postgres, S3 | REST `/api/{service}/**`, `/actuator` |
| 24 | Notifications & UX | Notifications service (Java) | Postgres | REST `/notifications` |
| 25 | International / Cross-border | Payments + FX service (Java) | Postgres | REST `/fx` |
| 26 | Payments Acceptance (merchant) | Merchant service (Java) | Postgres | REST `/settlements` |
| 27 | Specialty / Niche | Specialty service (Java) | Postgres | REST `/products` |
| 28 | Credit Cards — advanced tooling | Cards service (Java) + Controls UI | Postgres | REST `/cards` |
| 29 | Super-App / Embedded / Wallets | Wallets service (Java) | Postgres | REST `/wallets` |
| 30 | Business Banking — depth | Business service (TS + Python) | Postgres | REST `/business` |
| 31 | Financial Inclusion / Rural / Agri | Inclusion service (Java) | Postgres | REST `/loans` |
| 32 | Advanced AI & Agentic Banking | aegis AI plane + aegis-mcp | Postgres | REST (aegis) + MCP tools |
| 33 | Financial Wellness & Personalisation | Insights service (Java) | Postgres | REST `/budgets` |
| 34 | Notifications / Alerts / UX | Notifications service (Java) | Postgres | REST `/notifications` |
| 35 | Statements / Documents / Self-Service | Documents service (Java) | Postgres | REST `/documents` |
| 36 | Rewards / Travel / Perks | Rewards service (Java) | Postgres | REST `/rewards` |
| 37 | New / Emerging niche | Emerging service (Java) | Postgres | REST `/deposits` |

## Feature-type → component summary

| Type | Primary component(s) | Count |
|---|---|---|
| **CORE** | Core banking + Accounts | 32 |
| **PAY** | Payments | 42 |
| **CARD** | Cards | 29 |
| **LEND** | Lending | 32 |
| **WEALTH** | Wealth | 43 |
| **BIZ** | Business | 57 |
| **SEC** | Fraud + Identity | 32 |
| **AI** | AI Platform | 44 |
| **DATA** | Data platform | 45 |
| **OPEN** | Open Banking | 7 |
| **LIFE** | Lifestyle / Channels | 39 |
| **ESG** | ESG | 16 |
| **COMP** | Compliance | 25 |
| **ACC** | Channels (WCAG 2.2 AA) | 12 |
| **PLAT** | Platform / Data / Infra | 25 |

> Counts are by **primary** feature type; a few features span multiple types, so the by-type total (~480) is approximate and reconciles to the ~485 catalog total in Appendix A.

## Coverage notes

- **Implemented today:** (AI + Risk + Compliance plane) covers types **SEC, AI, COMP** and parts of **LEND/WEALTH/DATA**.
- **Built (Java services):** CORE, PAY, CARD, BILL, LEND, WEALTH, INSIGHTS, CREDIT, SEC, BIZ, TREASURY, OPEN, LIFE, ESG, DIGITAL-ASSETS, REWARDS, INSURANCE, KIDS, PRIVATE, SUSTAIN, MERCHANT, WALLETS, INCLUSION, SPECIALTY, SUPER-APP, EMERGING (27 services).
- **AI use cases:** see `../../01-business-and-strategy/14_feature_catalog.md` (~46 use cases mapped to the same components).
- **Language/framework per domain:** see `../../04_engineering_and_code/01_codebase_organization_and_standards/04_language_and_framework_mapping.md`.

## AI use-case traceability (7 domains → components)

| AI domain | Implementing component(s) |
|---|---|
| Personalisation & insights | Insights service + Data (ClickHouse/Iceberg) + AI Platform |
| Customer servicing | AI Platform (agents) + BFF + Guard |
| Fraud & financial crime | Fraud + Neo4j + Qdrant |
| Compliance (KYC/AML) | Compliance + Neo4j/Qdrant + Audit |
| Wealth & product | Wealth service + AI Platform + Core product engine |
| Payments & money movement | Payments service + Fraud + payment agent |
| Ops & engineering | AI Platform (ops agents) + Observability + Data |

## Coverage & gaps

- **Complete:** all 37 domains have ≥1 implementing component, a data store, and an API surface (table above).
- **Implemented today:** (AI + Risk + Compliance) covers SEC, AI, COMP and parts of LEND/WEALTH/DATA.
- **Infra (built):** API Gateway reverse proxy + bearer-auth filter + token-bucket rate limit + Actuator/OTel; event backbone & persistence abstractions (in-memory drop-ins for Kafka/Postgres).
- **To build (platform hardening):** swap in-memory event/persistence for Kafka + Postgres, Keycloak/Ory JWKS validation, real channels/observability.
- **NFR baseline:** applies to every domain (see `03_non_functional_requirements_matrix.md`).
- **AI use cases:** 46, mapped to the same components (see `../../01-business-and-strategy/14_feature_catalog.md`).

## Full feature detail

The authoritative feature list is [14_feature_catalog.md](../../01-business-and-strategy/14_feature_catalog.md) (37 sections, ~485 features + ~46 AI use cases, tagged `[TYPE] [PRIORITY] [PROVEN]`).
