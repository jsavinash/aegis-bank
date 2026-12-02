# Model Cards

## Fraud scorer (`fraud`)
- **Purpose:** score a transaction for fraud risk (hot path).
- **Type:** logistic regression over `velocity_1h`, `merchant_risk` (extendable).
- **Training:** `ModelServer.train` on labelled examples (deterministic gradient descent).
- **Metrics:** training accuracy (see `ModelRegistry`); target ≥ 0.95 on the tagged suite.
- **Serving:** `ModelScorer(served=...)`; offline default rules fallback.
- **Limitations:** stand-in; production replaces with a GNN/GBM.
- **Fairness/risk:** no protected attributes; human review on high scores.

## Aegis-IR investigation (multi-agent)
- **Purpose:** turn an AML alert into a grounded, cited case.
- **Type:** LangGraph-shaped specialist graph (evidence → typology → network → narrative → QA) + HITL.
- **Eval:** tagged suite (fact/multi-hop/temporal/unanswerable); gate mean ≥ 0.95.
- **Guardrails:** fail-closed input/output/tool-call rails; groundedness gate.
- **Limitations:** deterministic stand-ins; production uses LangGraph + Temporal + real models.

## Guardrail classifier (`llama-guard`)
- **Purpose:** block injection/PII/unsafe content.
- **Type:** model-backed classifier (Llama Guard 4) with regex offline default.
- **Metrics:** precision/recall on a red-team set (to be populated).
- **Risk:** fail-closed on error.