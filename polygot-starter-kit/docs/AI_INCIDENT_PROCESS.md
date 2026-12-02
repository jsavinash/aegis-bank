# AI Incident Response Process

## Severity
- **SEV1** — AI caused/enabled financial loss, data leak, or regulatory breach.
- **SEV2** — AI degraded (wrong decisions, outage) with customer impact.
- **SEV3** — AI quality regression caught by eval, no customer impact.

## Detect
- SLO alerts (`/ops/slo`), eval gate failures, guardrail blocks, audit anomalies.

## Contain (first 15 min)
1. **Fail closed** — disable the affected feature/model (feature flag).
2. **Revert** — redeploy last known-good model version (registry).
3. **Notify** — AI Lead, Security, Compliance (SEV1/2).

## Eradicate & recover
- Patch/rollback; replay durable runs from last checkpoint.
- Re-run eval gate; verify `/core/balance` and audit continuity.

## Postmortem (48h)
- Timeline, root cause, data impact, corrective actions; update model card + threat model.

## Roles
See `docs/RACI.md` (AI incident: AI Lead accountable, SRE responsible).