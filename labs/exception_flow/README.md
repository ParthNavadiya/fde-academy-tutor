# Day 3 Module 1 — Exceptions and control flow

Open Masterclass tutor → Day 3 → Module 1 → Read all 4 lessons. Each contains diagrams, explanations, practice, five authored quiz questions, four interview answers, a local simulation and exact runnable source.

Run from the project root:
```bash
for n in 1 2 3 4; do
  .venv/bin/python -m labs.exception_flow.lesson_$n
done
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 .venv/bin/python -m pytest -q labs/exception_flow/test_lessons.py
```

| File | Topics |
|---|---|
| lesson_1.py | Integer text, illustrative 1–1000 range, narrow exception scope, per-record review |
| lesson_2.py | try/except/else/finally, pending return, downstream failure and propagation |
| lesson_3.py | Dependency-injected stream opener, JSON syntax vs shape, context-manager ownership and closure |
| lesson_4.py | Domain exception taxonomy, explicit cause and illustrative 400/503/502/200 outcomes |

All sources use standard library only. The word counter is a deterministic fake, not an AI model or evaluation. Input bounds and HTTP-style outcome mapping are illustrative choices. No live network calls, actual HTTP endpoint, retry policy, authorization, durable audit or real production resource limits are implemented. Only selected timeout/connection failures are translated; actual provider SDKs require adapter-specific classification. The list and StringIO examples use small in-memory input. Context managers guarantee ordinary Python cleanup when acquisition succeeds, not cleanup after an abrupt process crash. Never expose sensitive raw exception chains. Run full regression via `./test.sh`; with Chromium installed, `FDE_BROWSER_MODULE=3.1 TEST_PORT=8001 ./test.sh --browser`.
