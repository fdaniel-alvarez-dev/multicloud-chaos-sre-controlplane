#!/usr/bin/env bash
set -euo pipefail

need() {
  command -v "$1" >/dev/null 2>&1 || {
    echo "Missing required dependency: $1" >&2
    exit 1
  }
}

need docker
need kind
need kubectl
need helm
need python3

PY_VER="$(python3 -c 'import sys; print(f\"{sys.version_info.major}.{sys.version_info.minor}\")')"
if [[ "$PY_VER" != "3.11" ]]; then
  echo "Expected Python 3.11, found $PY_VER. Proceeding, but local quickstart is validated on 3.11." >&2
fi

mkdir -p .state

