# Cost and ROI Summary

> **Scope:** all features + AI use cases are in scope per [`in_scope_and_out_of_scope.md`](../05_scope_and_boundaries/in_scope_and_out_of_scope.md); out of scope: physical branches, proprietary payment scheme, own core-ledger build.

## Cost model (order-of-magnitude)

| Bucket | Notes | Relative cost |
|---|---|---|
| **Core banking (OSS self-hosted)** | Apache Fineract/Mifos X; no licence, run/DR cost | Medium (fixed) |
| **Cloud infra** | Kubernetes, GPU (vLLM), storage, streaming | Medium |
| **Open data + enrichment** | OpenSanctions + open KYC/AML/fraud feeds | Low |
| **Frontier LLM API (unavoidable)** | OpenAI/Anthropic/Gemini via LiteLLM; offset by self-host | Medium (controllable) |
| **Paid consortium data (optional)** | ComplyAdvantage/Alloy/Unit21/Sift; only where coverage requires | Medium |
| **AI inference** | Routed; self-host for residency | Medium (controllable) |
| **Engineering** | Platform, AI, channels, security | High (people) |
| **Compliance & audit** | Pen-test, model validation | Low–medium |

## ROI worked example (KYC/reconciliation workflow)

- 3,000 cases/month × 18 min analyst time = 900 hrs/month.
- With AI first-pass: ~4 min/case → 200 hrs/month.
- **Saved: 700 hrs/month** ≈ $28k–$42k/month (loaded $40–60/hr).
- Against a $35k–$80k build + low-thousands/month run → **payback 60–120 days**.

## Value pools (annual, illustrative — conservative vs target)

> The **Conservative** column is used for the ROI case; the **Target** column is the aspirational goal from [`03_business_goals_and_kpis.md`](../03_business_goals_and_kpis.md). They differ by design (conservative ROI vs stretch target).

| Use case | Conservative (ROI) | Target |
|---|---|---|
| Fraud | 5–10% fraud-loss reduction (bps of volume) | 30–50% reduction |
| Servicing | 10–20% contact-deflection efficiency | 25–40% deflection |
| AML | 15% compliance manual-work reduction | ~70% analyst time per alert |
| Underwriting | Faster decisions, thin-file expansion | — |

## Measurement discipline

Track **business metrics** (fraud-loss bps, cost per contact, alert-to-filing), compare before/after, attribute conservatively. Avoid lab accuracy claims without business outcomes.

> A detailed model is provided in [`financial_model.csv`](./financial_model.csv) (low/high annual cost, value pools, and payback).
