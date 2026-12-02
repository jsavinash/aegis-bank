# Threat Model (STRIDE-lite)

| Threat | Vector | Mitigation |
|---|---|---|
| **Spoofing** | Stolen token / no auth | Bearer auth (`auth_mode=enforce`), role gates, step-up (passkey/OTP) on approvals |
| **Tampering** | Modified request/state | Idempotency keys, append-only audit, durable checkpoints, double-entry ledger |
| **Repudiation** | "I didn't approve" | Immutable `audit_events` (actor, action, resource), supervisor actor on file |
| **Information disclosure** | PII leak via model/logs | Guardrails block PII/injection; redaction before logging; tenant isolation (Qdrant filters) |
| **Denial of service** | Runaway cost/volume | Token budget (`BudgetExceeded`), rate limits at APISIX, fail-closed guardrails |
| **Elevation of privilege** | Role bypass | Least-privilege MCP tool roles, `require_roles`, admin-only writes |
| **Prompt injection** | Malicious alert/document text | Input/output/tool-call rails; classifier; never trust tool results |
| **Supply chain** | Malicious model/package | SBOM in CI, `pip-audit`, image signing (pending), pinned models |

**Assumptions:** TLS everywhere; secrets in Vault; audit store WORM; models pinned by version.