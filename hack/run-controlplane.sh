#!/usr/bin/env bash
set -euo pipefail

./hack/setup-venv.sh >/dev/null

mkdir -p .state
LOG=".state/controlplane.log"
PID=".state/controlplane.pid"

if [[ -f "${PID}" ]] && kill -0 "$(cat "${PID}")" 2>/dev/null; then
  echo "control plane already running (pid $(cat "${PID}"))"
  exit 0
fi

echo "Starting control plane on http://127.0.0.1:8000"
source .venv/bin/activate
nohup uvicorn controlplane.api:app --host 127.0.0.1 --port 8000 >"${LOG}" 2>&1 &
echo $! > "${PID}"

