#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
if [ ! -x .venv/bin/python ] || [ ! -f frontend/dist/index.html ]; then
  echo "Run ./setup.sh first."; exit 1
fi
echo "FDE Academy: http://127.0.0.1:8000"
echo "Keep this Terminal window running. Stop with Ctrl+C."
exec .venv/bin/python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
