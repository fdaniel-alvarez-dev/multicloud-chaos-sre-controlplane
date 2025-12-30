#!/usr/bin/env bash
set -euo pipefail

kill_if_running() {
  local pid_file="$1"
  if [[ -f "${pid_file}" ]]; then
    local pid
    pid="$(cat "${pid_file}")"
    if kill -0 "${pid}" 2>/dev/null; then
      kill "${pid}" >/dev/null 2>&1 || true
    fi
    rm -f "${pid_file}"
  fi
}

kill_if_running ".state/controlplane.pid"
for f in .state/pf-*.pid; do
  [[ -e "$f" ]] || continue
  kill_if_running "$f"
done

if kind get clusters | grep -q "^cluster-a$"; then
  kind delete cluster --name cluster-a >/dev/null
fi
if kind get clusters | grep -q "^cluster-b$"; then
  kind delete cluster --name cluster-b >/dev/null
fi

echo "Destroyed kind clusters and stopped local processes."

