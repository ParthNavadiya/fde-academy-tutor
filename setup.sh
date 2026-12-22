#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
if ! command -v node >/dev/null || ! command -v npm >/dev/null || ! command -v python3 >/dev/null; then
  echo "Install Node.js 20+ and Python 3.11+ first."; exit 1
fi
python3 -c 'import sys; assert sys.version_info >= (3,11), "Python 3.11+ required"'
node -e 'if(+process.versions.node.split(".")[0]<20)process.exit(1)' || { echo "Node.js 20+ required"; exit 1; }
python3 -m venv .venv
.venv/bin/python -m pip install -r backend/requirements.txt
(cd frontend && npm ci --no-audit --no-fund && npm run build)
mkdir -p data
echo "Setup finished. Run ./start.sh"
