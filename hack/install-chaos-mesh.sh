#!/usr/bin/env bash
set -euo pipefail

helm repo add chaos-mesh https://charts.chaos-mesh.org >/dev/null
helm repo update >/dev/null

install_cm() {
  local cluster="$1"
  echo "Installing Chaos Mesh into ${cluster}"
  kubectl --context "kind-${cluster}" create namespace chaos-mesh --dry-run=client -o yaml | kubectl --context "kind-${cluster}" apply -f - >/dev/null
  helm upgrade --install chaos-mesh chaos-mesh/chaos-mesh \
    --kube-context "kind-${cluster}" \
    --namespace chaos-mesh \
    --values k8s/helm/chaos-mesh-values.yaml >/dev/null
}

install_cm "cluster-a"
install_cm "cluster-b"

