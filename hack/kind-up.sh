#!/usr/bin/env bash
set -euo pipefail

create_cluster() {
  local name="$1"
  if kind get clusters | grep -q "^${name}$"; then
    echo "kind cluster ${name} already exists"
    return 0
  fi

  echo "Creating kind cluster: ${name}"
  kind create cluster --name "${name}" --wait 120s
}

create_cluster "cluster-a"
create_cluster "cluster-b"

