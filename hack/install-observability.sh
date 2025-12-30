#!/usr/bin/env bash
set -euo pipefail

helm repo add prometheus-community https://prometheus-community.github.io/helm-charts >/dev/null
helm repo update >/dev/null

install_stack() {
  local cluster="$1"
  echo "Installing kube-prometheus-stack into ${cluster}"
  kubectl --context "kind-${cluster}" create namespace monitoring --dry-run=client -o yaml | kubectl --context "kind-${cluster}" apply -f - >/dev/null
  helm upgrade --install kube-prometheus-stack prometheus-community/kube-prometheus-stack \
    --kube-context "kind-${cluster}" \
    --namespace monitoring \
    --values k8s/helm/kube-prometheus-stack-values.yaml >/dev/null
}

install_stack "cluster-a"
install_stack "cluster-b"

