# Cloud Infrastructure Topology

> **Open-source only, self-hosted.** All data services run as open-source operators on Kubernetes (data residency, no paid managed services).

## Topology

`mermaid
flowchart TD
 CDN --> LB[Global LB - MetalLB/Envoy]
 LB --> VPC1[VPC - Region A]
 LB --> VPC2[VPC - Region B - warm standby]
 subgraph RegionA[VPC - Region A]
 K8s[Kubernetes cluster - 3 AZs]
 PG[(PostgreSQL - CloudNativePG)]
 REDIS[(Redis - self-managed)]
 KAFKA[(Kafka - Strimzi)]
 OBJ[(MinIO - Iceberg)]
 QDR[(Qdrant)]
 NEO[(Neo4j)]
 end
`

## Accounts / clusters

| Cluster | Purpose |
|---|---|
| **prod** | Production workloads |
| **staging** | Pre-prod |
| **dev** | Development |
| **security** | Logs, audit, security tooling |
| **shared** | Networking, DNS, CI/CD |

## Networking

- **VPC** per environment; private subnets for data.
- **WireGuard** mesh for cross-region connectivity.
- **CNI** (Cilium) for pod networking and network policies.
- **Coraza / ModSecurity WAF** at the edge (via APISIX).

## Data services (all OSS operators on Kubernetes)

- **PostgreSQL (CloudNativePG)** (multi-AZ) — transactional.
- **MinIO** — S3-compatible Iceberg lakehouse (versioned).
- **Kafka (Strimzi)** — events.
- **Redis** — hot state.
- **Qdrant / Neo4j** — self-managed on Kubernetes (GPU nodes for vLLM).

## Environments

dev → staging → prod; all defined in Terraform; prod parity with staging.