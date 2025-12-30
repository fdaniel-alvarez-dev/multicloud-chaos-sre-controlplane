#!/usr/bin/env bash
set -euo pipefail

LOG=".state/controlplane.log"
touch "${LOG}"
tail -n 200 -f "${LOG}"

