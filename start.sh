#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
if [ ! -x .venv/bin/python ] || [ ! -f frontend/dist/index.html ]; then
  echo "Run ./setup.sh first."; exit 1
fi
PORT=${1:-${FDE_PORT:-8000}}
if [[ ! "$PORT" =~ ^[0-9]{1,5}$ ]] || (( 10#$PORT < 1 || 10#$PORT > 65535 )); then
  echo "Use a valid port, e.g. ./start.sh 8001"; exit 1
fi
echo "FDE Academy: http://127.0.0.1:$PORT"
echo "Keep this Terminal window running. Stop with Ctrl+C."
exec .venv/bin/python -m uvicorn backend.main:app --host 127.0.0.1 --port "$PORT"
