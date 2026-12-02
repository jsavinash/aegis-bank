# Disaster Recovery Runbook (Aegis)

**Scope:** AI plane + core banking + data. **RTO:** 1h · **RPO:** 5min.

## 1. Backup
- **Postgres:** nightly `pg_dump` + WAL archiving to object store (encrypted).
- **Kafka:** topic replication (RF=3) + tiered storage; no backup needed.
- **Iceberg/S3:** versioned bucket + object lock for audit tables.
- **Secrets:** Vault snapshot; KMS key escrow.
- **Models:** registry artifacts (MLflow) + serving images in registry.

## 2. Restore (per component)
1. **Postgres:** restore latest base + replay WAL to target time; run `drizzle-kit migrate`.
2. **Kafka:** re-point consumers; replay from retained offset.
3. **AI plane:** redeploy `aegis` image; `make eval` gate must pass before traffic.
4. **Core banking:** restore Fineract DB; reconcile ledger balances (`GET /core/entries`).
5. **Audit:** verify `audit_events` hash chain/row count; export examiner pack.

## 3. Failover
- DNS/ingress switch to standby region (Argo CD sync).
- GPU node pools: pre-warmed vLLM replicas; else degrade to `MockLLM`/rules (offline-safe).
- Durable runs resume from last checkpoint (`DurableRunner` + Postgres checkpointer).

## 4. Validation
- `GET /health`, `POST /investigation/eval` (gate), `GET /core/balance/{id}`.
- Replay a sample of `ledger.posted` events; confirm case audit continuity.

## 5. Postmortem
- Record timeline, data loss window, and corrective actions; file within 48h.