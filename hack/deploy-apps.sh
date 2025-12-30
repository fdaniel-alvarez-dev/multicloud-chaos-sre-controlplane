#!/usr/bin/env bash
set -euo pipefail

apply_to() {
  local cluster="$1"
  echo "Deploying apps + monitoring objects into ${cluster}"
  kubectl --context "kind-${cluster}" apply -f k8s/apps/podinfo.yaml >/dev/null
  kubectl --context "kind-${cluster}" apply -f k8s/observability/prometheus-rules.yaml >/dev/null

  echo "Waiting for deployments to be ready (${cluster})"
  kubectl --context "kind-${cluster}" -n apps rollout status deploy/podinfo --timeout=120s >/dev/null
  kubectl --context "kind-${cluster}" -n apps rollout status deploy/loadgen --timeout=120s >/dev/null
}

apply_to "cluster-a"
apply_to "cluster-b"

