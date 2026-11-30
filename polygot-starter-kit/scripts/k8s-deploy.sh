#!/usr/bin/env bash
# Deploy the WHOLE Aegis project locally on Kubernetes (kind):
#   27 Java microservices + API Gateway + aegis (AI) + api (TS BFF) + data-platform (CronJob).
#
# Prerequisites: docker, kubectl, kind (https://kind.sigs.k8s.io).
# The JDK 21 / Python / Node builds happen inside Docker, so no local toolchain is required.
#
# Usage: ./scripts/k8s-deploy.sh [--no-build]
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
CLUSTER="${CLUSTER:-aegis}"
BUILD=1
[ "${1:-}" = "--no-build" ] && BUILD=0

# service -> Dockerfile
JAVA=(accounts payments cards billpay lending wealth insights credit security business treasury
  openbanking notifications documents rewards insurance kids privatebanking sustainability
  digitalassets merchant wallets inclusion specialty superapp emerging api-gateway)
PY_APPS=(aegis data-platform)

command -v docker >/dev/null || { echo "docker not found"; exit 1; }
command -v kubectl >/dev/null || { echo "kubectl not found"; exit 1; }
command -v kind >/dev/null || { echo "kind not found (https://kind.sigs.k8s.io)"; exit 1; }

if ! kind get clusters 2>/dev/null | grep -q "^${CLUSTER}$"; then
  echo "==> creating kind cluster '${CLUSTER}' with ingress"
  cat <<EOF | kind create cluster --name "${CLUSTER}" --config=-
kind: Cluster
apiVersion: kind.x-k8s.io/v1alpha4
nodes:
- role: control-plane
  kubeadmConfigPatches:
  - |
    kind: InitConfiguration
    nodeRegistration:
      kubeletExtraArgs:
        node-labels: "ingress-ready=true"
  extraPortMappings:
  - containerPort: 80
    hostPort: 8080
    protocol: TCP
  - containerPort: 443
    hostPort: 8443
    protocol: TCP
EOF
fi

build_and_load () { # $1 image tag, $2 dockerfile
  echo "==> building $1"
  docker build -f "${ROOT}/$2" -t "$1" "${ROOT}"
  echo "==> loading $1 into kind"
  kind load docker-image "$1" --name "${CLUSTER}"
}

if [ "$BUILD" = "1" ]; then
  build_and_load "aegis/java:local" "Dockerfile.java-all"
  for app in "${PY_APPS[@]}"; do build_and_load "aegis/${app}:local" "Dockerfile.${app}"; done
  build_and_load "aegis/api:local" "Dockerfile.api"
fi

echo "==> installing ingress-nginx"
kubectl apply -f https://raw.githubusercontent.com/kubernetes/ingress-nginx/main/deploy/static/provider/kind/deploy.yaml
kubectl wait --namespace ingress-nginx --for=condition=ready pod --selector=app.kubernetes.io/component=controller --timeout=180s

echo "==> applying manifests"
kubectl apply -k "${ROOT}/infra/k8s"

echo "==> waiting for pods"
kubectl wait --namespace aegis --for=condition=ready pod --all --timeout=600s || true
kubectl get pods -n aegis

echo
echo "==> deployed. Add '127.0.0.1 aegis.local' to /etc/hosts, then:"
echo "    curl -H 'Authorization: Bearer dev' http://aegis.local:8080/api/accounts"
echo "    curl http://aegis.local:8080/bff/health"