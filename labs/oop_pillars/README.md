# Day 2 Module 3 — Four OOP pillars and composition

Open **Masterclass tutor → Day 2 → Module 3 → Read all 6 lessons**. Each lesson includes a full standalone example, conceptual browser simulation, diagram, practice, interview answers and five authored knowledge questions.

From the repository root:

```bash
.venv/bin/python -m labs.oop_pillars.lesson_1
.venv/bin/python -m labs.oop_pillars.lesson_2
.venv/bin/python -m labs.oop_pillars.lesson_3
.venv/bin/python -m labs.oop_pillars.lesson_4
.venv/bin/python -m labs.oop_pillars.lesson_5
.venv/bin/python -m labs.oop_pillars.lesson_6
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 .venv/bin/python -m pytest -q labs/oop_pillars/test_lessons.py
```

| Lesson | Concepts |
|---|---|
| lesson_1.py | Encapsulation, abstraction, inheritance, polymorphism, composition |
| lesson_2.py | State machine, invariants, rejected changes, history snapshots |
| lesson_3.py | Polymorphic collaborators, injection, local recording fake |
| lesson_4.py | Subtyping, super, overriding, base validation and MRO |
| lesson_5.py | Duck typing, ABCs, structural protocols and limited runtime checks |
| lesson_6.py | Repository contract, validation, memory adapter, parameterized SQLite upsert |

The browser labs intentionally simulate each concept and are not external providers or databases. The exact Python code shown by the reader is executable in the trusted playground. The SQLite example uses :memory: and a single connection; the tests additionally verify file-backed persistence and the common signed 64-bit identifier range. No new dependency, model or paid service is required. These examples are not production authorization, tenant isolation, durable audit, concurrent transaction, or real email/SMS delivery implementations. An upsert is an explicit replacement policy, not a create-only operation or a complete idempotency guarantee.

Browser regression (after installing Playwright Chromium): `FDE_BROWSER_MODULE=2.3 TEST_PORT=8001 ./test.sh --browser`.
