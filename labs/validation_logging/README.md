# Day 3 Module 2 — Custom errors, logs and validation

Open Masterclass tutor → Day 3 → Module 2 → Read all 3 lessons.

Run these examples from the repository root:
```bash
for n in 1 2 3; do
  .venv/bin/python -m labs.validation_logging.lesson_$n
done
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 .venv/bin/python -m pytest -q labs/validation_logging/test_lessons.py
```

| Example | Concepts |
|---|---|
| lesson_1.py | Ticket domain error, explicit runtime validation, safe public replies and log metadata |
| lesson_2.py | Pydantic v2 strict fields, cross-field integer cents, error chaining, state transition conflicts |
| lesson_3.py | Controlled JSON fields, correlation ID, perf_counter, no-results vs errors, safe unexpected-error logging and propagation |

The examples use existing Pydantic v2 and standard library; no real provider or paid API. Invoice bounds, statuses, code mappings and draft-only approval are illustrative choices. The approval is a proposal, not a persistent transition, financial operation or authorization check. Real service requires authenticated scope, authoritative state and atomic update. The ticket demonstration ignores extra keys; the invoice demonstration forbids them. The logger instances and field values are controlled within the examples. A field-name allowlist and regex for IDs alone do not establish trust or universal redaction. No actual log storage/transport, retention, privacy guarantee, traces, real model quality or measured AI latency. Demo times are injected fakes. Real deployment should use server-generated correlation IDs and restricted diagnostics, avoid raw sensitive values, and assess log policies.

Full regression: `./test.sh`. With Playwright Chromium installed: `FDE_BROWSER_MODULE=3.2 TEST_PORT=8001 ./test.sh --browser`.
