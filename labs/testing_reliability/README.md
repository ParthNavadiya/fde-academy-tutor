# Day 3 Module 5 — Testing: unit, integration and regression

Open **Masterclass tutor → Day 3 → Module 5 → Read all 5 lessons**.

```bash
for n in 1 2 3 4 5; do
  .venv/bin/python -m labs.testing_reliability.lesson_$n
done
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 .venv/bin/python -m pytest -q labs/testing_reliability/test_lessons.py
```

| Lesson | Executable example |
|---|---|
| 1 | AAA, deterministic threshold, deliberate boundary regression exercise |
| 2 | Injected ERP gateway, mock return and exception, interaction assertions |
| 3 | Actual FastAPI/Pydantic/SQLite integration via httpx.ASGITransport; response and storage contracts |
| 4 | Real pytest parametrization, tmp_path, yield fixture and isolation, run from a temporary test module |
| 5 | AI adviser mock, safe review fallback, negative save/notify assertions and partial failure |

Examples run with the existing Python 3.11+ dependencies, no external model/paid API and no production data. Lesson 3 initializes a disposable database in the app factory; the in-process transport does not test a deployed socket, TLS, authentication or a real customer API. Lesson 4 runs real pytest in a temporary file and prints actual case counts; failures emit pytest diagnostics and a nonzero exit code. Lesson 5 performs no real notification/payment and deliberately returns review_required without automatically creating a task on invalid/timeout responses. Mock call records do not establish actual persisted effects or AI semantic quality. Add representative labeled model evaluations and controlled deployed integration tests for production. Existing lesson IDs remain stable.

Full regression: `./test.sh`. With installed Playwright Chromium, focused interactive testing: `FDE_BROWSER_MODULE=3.5 TEST_PORT=8001 ./test.sh --browser`.
