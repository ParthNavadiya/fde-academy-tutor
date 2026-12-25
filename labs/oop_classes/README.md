# Day 2 Module 2 — OOP classes, objects, self and constructors

Four standalone offline Python examples. In Masterclass tutor choose Day 2 → Module 2 → Read all 4 lessons.

From the repository root:

```bash
.venv/bin/python -m labs.oop_classes.lesson_1
.venv/bin/python -m labs.oop_classes.lesson_2
.venv/bin/python -m labs.oop_classes.lesson_3
.venv/bin/python -m labs.oop_classes.lesson_4
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 .venv/bin/python -m pytest -q labs/oop_classes/test_lessons.py
```

| File | Concepts |
|---|---|
| lesson_1.py | Class, object, self, instance methods, identity and aliases |
| lesson_2.py | Validated constructor, independent instance state and comments |
| lesson_3.py | Class/static/instance methods, narrow from_dict, compatible subclass factory |
| lesson_4.py | Class/instance attributes, shadowing, shared list demonstration, properties, immutable comment snapshot |

The tutor shows and runs exactly these files. The browser labs are labeled concept simulations; actual Python behavior is covered by real tests. Examples are synthetic and deliberately in-memory. Class state and properties are not authorization, persistence, or concurrency controls. Underscores indicate non-public implementation details by convention. The deliberate shared-class-list bug is isolated inside its demonstration. No AI service or new dependencies are needed.
