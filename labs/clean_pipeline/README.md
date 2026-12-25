# Day 2 Module 5 — Generators, decorators, SOLID and dependency injection

Open **Masterclass tutor → Day 2 → Module 5 → Read all 8 lessons**. Each section contains the exact runnable source, diagrams, comparisons, a conceptual interactive simulation, five authored quiz questions, interview answers and practice tasks.

From the repository root:

```bash
for n in 1 2 3 4 5 6 7 8; do
  .venv/bin/python -m labs.clean_pipeline.lesson_$n
done
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 .venv/bin/python -m pytest -q labs/clean_pipeline/test_lessons.py
```

| File | Concepts |
|---|---|
| lesson_1.py | Lazy review pipeline, tracing, provider contract and DI |
| lesson_2.py | Filtering, prefix consumption and bounded batches |
| lesson_3.py | Outcome recording, return and error preservation |
| lesson_4.py | Iterator identity, exhaustion, defaults and started-generator cleanup |
| lesson_5.py | Decorator factory, signature binding, wraps, ParamSpec and TypeVar |
| lesson_6.py | SRP/OCP, registry extension, quoted CSV parsing |
| lesson_7.py | LSP/ISP/DIP, focused protocols and provider result contract |
| lesson_8.py | Clean-architecture request/result, provider and repository ports, scoped sequential replay/conflict and lazy processing |

The examples are synthetic, synchronous and offline; no AI model, network service or additional dependency is needed. The word counter is a fake, not actual summarization or AI quality measurement. The growing seen list is a teaching trace and does not demonstrate a production bounded-memory log. Generator output must be consumed incrementally for memory benefits; do not claim constant-memory execution for materialized inputs. Wrappers target synchronous functions, not coroutine or generator execution. The CSV example parses small in-memory input, not arbitrary untrusted files.

The capstone validates request bounds, uses exact UTF-8 content fingerprints and a tuple of tenant/document IDs, and returns an existing result on identical sequential replay. This is a temporary memory repository, not production authorization, tenant isolation, durable transactions, concurrent exactly-once processing, or encryption. Production needs authorized tenant scope, durable concurrency/recovery controls, policy/model-versioned cache keys, model safety/quality checks and appropriate data retention. Provider failure/invalid output is not saved in the simple sequential flow; a batch fails fast rather than returning per-item error envelopes.

Run `./test.sh` for the full regression. With Playwright Chromium installed, run `FDE_BROWSER_MODULE=2.5 TEST_PORT=8001 ./test.sh --browser` for the eight-lesson focused browser checks.
