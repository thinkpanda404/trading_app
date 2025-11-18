#!/usr/bin/env bash
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"

if [[ -z "${VIRTUAL_ENV:-}" ]]; then
  echo "Activate your virtualenv first (source .venv/bin/activate)"
  exit 1
fi

cd "${PROJECT_ROOT}"
: "${MASTER_URL:=http://127.0.0.1:8000}"
: "${WORKER_PORT:=9001}"
echo "Starting worker on :${WORKER_PORT} targeting ${MASTER_URL}..."
uvicorn worker.service:app --host 0.0.0.0 --port "${WORKER_PORT}" --reload

