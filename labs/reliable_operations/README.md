# Day 3 Module 4 — Retry, timeout and idempotency

Open Masterclass tutor → Day 3 → Module 4 → Read all 5 lessons.

From the repository root:
```bash
for n in 1 2 3 4 5; do
  .venv/bin/python -m labs.reliable_operations.lesson_$n
done
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 .venv/bin/python -m pytest -q labs/reliable_operations/test_lessons.py
```

| Lesson | Topics |
|---|---|
| 1 | Transient vs permanent failures, bounded safe read attempts, lost acknowledgement |
| 2 | Nested cooperative asyncio deadlines, classified failures and capped delays |
| 3 | Stable tenant-scoped keys, replay, conflict and duplicate effect count |
| 4 | Capped exponential windows, full jitter arithmetic and retry budgeting |
| 5 | Atomic SQLite reservation, canonical request hash, ownership, replay and rollback |

Python 3.11+ standard library only; no network, actual payments, paid API or local LLM. Examples 1–3 use deterministic fakes, not real provider latency. Lesson 4 is a pure planner, not a real-time scheduler; use monotonic elapsed time, actual random sampling, deadline and recheck after wait in a real policy. Lesson 5 commits a simulated local effect and final status in one transaction; it does not guarantee exactly-once external effects. Use authenticated scopes, documented provider contracts, durable operation keys and reconciliation. SQLite helpers expect separate connections per worker and no active transaction. Pending expiry alone does not justify replay. Run full regression via `./test.sh`; with installed Chromium use `FDE_BROWSER_MODULE=3.4 TEST_PORT=8001 ./test.sh --browser`.
