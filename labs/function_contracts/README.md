# Day 2 Module 1 — Functions, scope and reusable contracts

Five runnable offline lessons. In the tutor, open Day 2 → Module 1 → Read all 5 lessons.
The displayed source is identical to each standalone Python file; examples need no AI service.

From the repository root:

```bash
.venv/bin/python -m labs.function_contracts.lesson_1
.venv/bin/python -m labs.function_contracts.lesson_2
.venv/bin/python -m labs.function_contracts.lesson_3
.venv/bin/python -m labs.function_contracts.lesson_4
.venv/bin/python -m labs.function_contracts.lesson_5
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 .venv/bin/python -m pytest -q labs/function_contracts/test_lessons.py
```

| File | Concepts |
|---|---|
| lesson_1.py | Function contracts, return values, explicit type/range validation, filtering validated tickets |
| lesson_2.py | Positional-only, keyword-only, omitted and mutable defaults, list ownership |
| lesson_3.py | Pure calculation, print vs return, non-mutating updates |
| lesson_4.py | Collection, unpacking, explicit and allowlisted arguments |
| lesson_5.py | LEGB, nonlocal, closure factories, late binding and independent counters |

All values and policies are synthetic. Invoice calculation functions take integer paise; the quote permits zero quantity, unlike the positive invoice line contract in Day 1. The known ticket and pure subtotal examples assume upstream validation. A closure counter is not durable or automatically thread-safe, and option allowlisting is not authorization. Browser labs are concept simulations. The complete Python examples are executable in the trusted playground.

The deliberate mutable-default and missing-nonlocal bugs are isolated demonstrations and are not used by the application.
