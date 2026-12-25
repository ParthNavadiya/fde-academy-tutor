#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
PYTHON=${PYTHON:-.venv/bin/python}
"$PYTHON" -m unittest discover -s tests -v
PYTHONPATH=labs "$PYTHON" -m unittest -v test_masterclass
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 "$PYTHON" -m pytest -p pytest_asyncio.plugin -q labs/pytest_masterclass labs/invoice_review/test_project.py labs/function_contracts/test_lessons.py labs/oop_classes/test_lessons.py labs/oop_pillars/test_lessons.py labs/data_contracts/test_lessons.py labs/clean_pipeline/test_lessons.py labs/exception_flow/test_lessons.py labs/validation_logging/test_lessons.py labs/concurrent_workflows/test_lessons.py labs/reliable_operations/test_lessons.py labs/testing_reliability/test_lessons.py labs/http_contracts/test_lessons.py
(cd frontend && npm run build)
node tests/oop-pillars-render.mjs
node tests/data-contracts-render.mjs
node tests/clean-pipeline-render.mjs
node tests/exception-flow-render.mjs
node tests/validation-logging-render.mjs
node tests/concurrent-workflows-render.mjs
node tests/reliable-operations-render.mjs
node tests/testing-reliability-render.mjs
node tests/http-contracts-render.mjs
if [ "${1:-}" = "--browser" ]; then
  TEST_PORT=${TEST_PORT:-8000}
  export TEST_BASE_URL="http://127.0.0.1:$TEST_PORT"
  if curl -sf "$TEST_BASE_URL/api/health" >/dev/null; then
    echo "Stop the running local academy server before browser tests."; exit 1
  fi
  TEST_DIR="$(mktemp -d)"
  export FDE_DB="$TEST_DIR/browser-test.sqlite3"
  "$PYTHON" -m uvicorn backend.main:app --host 127.0.0.1 --port "$TEST_PORT" > /tmp/fde-academy-browser.log 2>&1 &
  PID=$!
  trap 'kill "$PID" 2>/dev/null || true; rm -rf "$TEST_DIR"' EXIT
  for i in $(seq 1 30); do curl -sf "$TEST_BASE_URL/api/health" >/dev/null && break; sleep 1; done
  kill -0 "$PID" 2>/dev/null || { echo "Test server failed to start"; exit 1; }
  curl -sf "$TEST_BASE_URL/api/health" >/dev/null
  (cd frontend && node ../tests/browser.mjs)
fi
