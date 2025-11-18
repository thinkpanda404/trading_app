#!/usr/bin/env bash
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"

if [[ -z "${VIRTUAL_ENV:-}" ]]; then
  echo "Activate your virtualenv first (source .venv/bin/activate)"
  exit 1
fi

cd "${PROJECT_ROOT}"
echo "Starting master API on :8000..."
uvicorn master.api:app --host 0.0.0.0 --port 8000 --reload

