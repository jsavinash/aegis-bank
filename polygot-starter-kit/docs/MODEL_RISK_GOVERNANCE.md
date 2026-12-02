# Model Risk Governance

## 1. Model inventory
Every model is registered in `model_registry` (name, version, metrics) and has a model card (`docs/MODEL_CARDS.md`).

## 2. Approval workflow
1. **Propose** — owner files a model card + eval plan.
2. **Validate** — independent validation runs the tagged suite; gate mean ≥ 0.95.
3. **Approve** — AI Lead + Compliance sign-off (recorded).
4. **Deploy** — champion; shadow/challenger in parallel.
5. **Monitor** — SLO + drift (`/ops/slo`); alerts on regression.
6. **Retire** — archive model + card; revoke serving.

## 3. Ongoing monitoring
- Eval gate on every change (CI).
- Drift/quality dashboards (SLO tracker).
- Champion/challenger comparison via registry versions.

## 4. Records
Model cards, eval runs (`eval_runs`), approvals, and incidents are retained per compliance policy.