# Capacity Model (baseline)

**Assumptions:** P3 scale, 10k TPS peak, 99.95% uptime.

| Plane | Sizing | Notes |
|---|---|---|
| API (FastAPI) | 6×2 vCPU, HPA 3–12 | stateless; auth + guardrails per request |
| Inference (vLLM) | 2×A10G per replica, HPA on queue | OSS open weights; frontier via LiteLLM |
| Fraud hot path | 4 vCPU, <150 ms | no LLM; in-memory model |
| Postgres | db.r6g.xlarge + read replica | ledger, cases, audit; WAL archiving |
| Kafka | 3 brokers, RF=3 | 7-day retention; tiered storage |
| Qdrant | 3 nodes, 16 GB RAM | tenant-filtered HNSW |
| Neo4j | 2 nodes (HA) | temporal KG |
| ClickHouse | 3 shards | OLAP over events |
| Redis | 2 nodes | cache/rate-limit |

**Cost controls:** token budget per run; GPU autoscaling; chargeback (pending).
**Bottlenecks:** vLLM throughput (scale replicas), Postgres audit writes (partition + WORM).