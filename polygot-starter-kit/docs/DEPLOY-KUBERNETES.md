# Deploy Aegis on Kubernetes (local kind)

This deploys the **whole project** on a local Kubernetes cluster: 27 Java microservices, the API
Gateway (reverse proxy + auth + rate limit), the `aegis` AI plane (FastAPI), the `api` TypeScript
BFF, and a `data-platform` CronJob.

## Prerequisites

- Docker (running)
- `kubectl`
- `kind` — https://kind.sigs.k8s.io (`brew install kind`)
- ~4 GB free RAM (27 JVM pods)

No local JDK/Python/Node is required — every image is built in a multi-stage Docker build
(`Dockerfile.java` uses a JDK 21 image; `Dockerfile.aegis`/`Dockerfile.data-platform` use Python
3.12; `Dockerfile.api` uses Node 22 + pnpm).

## One-command deploy

```bash
make k8s-deploy          # builds images, creates kind cluster, installs ingress, applies manifests
# or
./scripts/k8s-deploy.sh
```

Fast redeploy without rebuilding images:

```bash
make k8s-deploy-fast     # ./scripts/k8s-deploy.sh --no-build
```

## What gets deployed

| Layer | Workload | Port | Notes |
|---|---|---|---|
| Edge | `api-gateway` | 8000 | reverse proxy `/api/{service}/**`, bearer auth, rate limit, Actuator |
| AI | `aegis` | 8000 | FastAPI `/fraud`, `/aml`, `/cases`, `/kyc` |
| BFF | `api` | 3000 | Hono BFF (`/bff`) |
| Batch | `data-platform` | — | CronJob (hourly) |
| Domain | 26 services | 8080–8092 | accounts, payments, cards, …, emerging |

## Access

Add the host to `/etc/hosts` (kind maps port 8080 → cluster):

```bash
echo "127.0.0.1 aegis.local" | sudo tee -a /etc/hosts
```

```bash
# through the gateway (auth required)
curl -H 'Authorization: Bearer dev' http://aegis.local:8080/api/accounts

# BFF (no auth)
curl http://aegis.local:8080/bff/health

# AI plane (via gateway)
curl -H 'Authorization: Bearer dev' http://aegis.local:8080/api/aegis/health
```

## Operations

```bash
make k8s-status          # kubectl get pods -n aegis
kubectl logs -n aegis deploy/accounts
kubectl rollout restart -n aegis deploy/payments
make k8s-delete          # kind delete cluster --name aegis
```

## Configuration

- `infra/k8s/configmap.yaml` — `EVENT_BACKEND`, `PERSISTENCE_BACKEND` (both `inmemory` today).
- Swap to production by replacing `InMemoryEventBus`/`InMemoryPersistence` with Kafka/Postgres
  implementations behind the same interfaces (no service code change).
- `infra/k8s/services/*.yaml` — one Deployment+Service per domain (generated).
- `infra/k8s/ingress.yaml` — nginx Ingress (`/bff` → api, `/` → api-gateway).

## Notes

- Pods use TCP readiness/liveness probes; give the JVMs ~45s to become ready on first boot.
- Images are built with `imagePullPolicy: IfNotPresent` and loaded into kind directly.
- The `data-platform` CronJob runs the demo pipeline hourly; check `kubectl logs -n aegis job/...`.