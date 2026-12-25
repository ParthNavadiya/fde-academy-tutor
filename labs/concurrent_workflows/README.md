# Day 3 Module 3 — Async, concurrency and parallelism

Open Masterclass tutor → Day 3 → Module 3 → Read all 6 lessons.

Run from the repository root:
```bash
for n in 1 2 3 4 5 6; do
  .venv/bin/python -m labs.concurrent_workflows.lesson_$n
done
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 .venv/bin/python -m pytest -q labs/concurrent_workflows/test_lessons.py
```

| File | Concepts |
|---|---|
| lesson_1.py | Sequential and concurrent simulated retrieval; peak active counter |
| lesson_2.py | Coroutine laziness, task scheduling and Event handshake |
| lesson_3.py | Semaphore bound, release/cleanup, actual thread offload |
| lesson_4.py | Gather order/failure, structured TaskGroup sibling cancellation |
| lesson_5.py | Explicit cancellation and expired deadline scope |
| lesson_6.py | Actual thread/process identity, spawned process pool, deterministic integer sums |

All examples use the standard library, with Python 3.11+ (existing project requirement). The event/sleep-based fake work is not real network I/O, real provider throughput, or speed benchmarking. The simulated two-second latency comparison assumes independent waits, unlimited capacity and negligible overhead. Semaphore bounds in-flight operations, not number of tasks created or requests per second. Cancellation is cooperative, not a thread kill or external rollback. The zero budget tests deterministic expiration at an await; positive deadlines need representative integration tests. Actual thread/process identity checks do not prove simultaneous CPU work or speed improvement. Process pools use spawn, importable built-ins and a main guard to suit playground `-c` execution and macOS script usage; worker processes add memory overhead. Choose small measured limits on an 8 GB laptop. No paid API or local model required. Run full regression `./test.sh`; with installed Chromium use `FDE_BROWSER_MODULE=3.3 TEST_PORT=8001 ./test.sh --browser`.
