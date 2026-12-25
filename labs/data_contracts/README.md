# Day 2 Module 4 — Dataclasses, type hints and runtime validation

Open **Masterclass tutor → Day 2 → Module 4 → Read all 5 lessons**. Each section includes the complete standalone source, diagrams, comparison tables, a concept simulation, interview questions and a five-question assessment.

From the repository root:

```bash
.venv/bin/python -m labs.data_contracts.lesson_1
.venv/bin/python -m labs.data_contracts.lesson_2
.venv/bin/python -m labs.data_contracts.lesson_3
.venv/bin/python -m labs.data_contracts.lesson_4
.venv/bin/python -m labs.data_contracts.lesson_5
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 .venv/bin/python -m pytest -q labs/data_contracts/test_lessons.py
```

| Lesson | Concepts |
|---|---|
| lesson_1.py | Generated dataclass methods, equality vs identity, integer paise arithmetic, asdict, unchecked annotations |
| lesson_2.py | default_factory, __post_init__, frozen, replace, shallow immutability |
| lesson_3.py | Type annotations vs runtime enforcement, bool edge case, TypeError and ValueError |
| lesson_4.py | Union, Optional, generics, explicit legacy ID normalization |
| lesson_5.py | Pydantic v2 strict nested schema, field and model validators, structured errors, JSON roundtrip |

Examples 1 and 3 intentionally show unchecked type annotations; these are teaching counterexamples, not production calculations. Lesson 4 allows bounded digit strings under an explicit legacy normalization policy; lesson 5 requires actual integer input. The invoice schema's illustrative bounds, INR-only currency, strict coercion, exact amount matching and forbidden extra fields are domain choices, not universal invoice rules. Pydantic models are mutable by default; validation has to be reapplied to untrusted updates, and model_copy(update=...) is not validation. Data schema acceptance is not factual grounding, tenant authorization, fraud detection or payment approval. Zero unit price is allowed in the demonstration. No real customer data or external model/API is used.

Pydantic v2 is already in the application's requirements. Run the complete suite with `./test.sh`. Focused browser regression (requires installed Playwright Chromium): `FDE_BROWSER_MODULE=2.4 TEST_PORT=8001 ./test.sh --browser`.
