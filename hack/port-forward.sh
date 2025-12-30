#!/usr/bin/env bash
set -euo pipefail

mkdir -p .state

pf() {
  local cluster="$1"
  local ns="$2"
  local svc="$3"
  local local_port="$4"
  local remote_port="$5"
  local pid_file=".state/pf-${cluster}-${ns}-${svc}-${local_port}.pid"

  if [[ -f "${pid_file}" ]] && kill -0 "$(cat "${pid_file}")" 2>/dev/null; then
    echo "port-forward already running: ${cluster} ${svc} -> ${local_port}"
    return 0
  fi

  echo "Starting port-forward (${cluster}) ${ns}/${svc}:${remote_port} -> 127.0.0.1:${local_port}"
  kubectl --context "kind-${cluster}" -n "${ns}" port-forward "svc/${svc}" "${local_port}:${remote_port}" \
    >".state/pf-${cluster}-${svc}-${local_port}.log" 2>&1 &
  echo $! > "${pid_file}"
}

# Prometheus + Grafana ports are deterministic for quickstart
pf "cluster-a" "monitoring" "kube-prometheus-stack-prometheus" "19090" "9090"
pf "cluster-a" "monitoring" "kube-prometheus-stack-grafana" "13000" "80"

pf "cluster-b" "monitoring" "kube-prometheus-stack-prometheus" "29090" "9090"
pf "cluster-b" "monitoring" "kube-prometheus-stack-grafana" "23000" "80"

cat > .state/ports.json <<'JSON'
{
  "prometheus": {
    "cluster-a": "http://127.0.0.1:19090",
    "cluster-b": "http://127.0.0.1:29090"
  },
  "grafana": {
    "cluster-a": "http://127.0.0.1:13000",
    "cluster-b": "http://127.0.0.1:23000"
  }
}
JSON

