# FDE Academy Tutor — Local-first 30-day AI engineering course

Built for an experienced React/Node developer transitioning into AI-focused Forward Deployed Engineering. A standalone React + TypeScript application served by FastAPI, with SQLite progress storage and optional local Ollama. No account, mandatory hosted AI service or API key is needed.

## Start on macOS (Apple Silicon or Intel)

Requirements: Node.js 20+ (current LTS preferred), npm, Python 3.11+ and a browser. First-time package installation requires internet. The setup builds the frontend from source. No Docker required for the academy itself.

1. Clone the repository (or unzip the source archive) into a writable folder, e.g. ~/Documents/fde-academy-tutor.
2. Open Terminal in that folder. If necessary, run `chmod +x setup.sh start.sh test.sh scripts/*.sh`.
3. Execute:

    ```bash
    ./setup.sh
    ./start.sh
    ```

4. Open **http://127.0.0.1:8000** in Chrome or Safari. Keep Terminal running. Ctrl+C stops the server; your SQLite progress remains saved.

After first setup, daily lessons and all offline content work without internet. If port 8000 is busy, run `./start.sh 8001` and open http://127.0.0.1:8001. If the screen is blank, try a hard reload in Chrome (Cmd+Shift+R), check `/api/health`, and rebuild with `(cd frontend && npm run build)` before restarting. The app is intentionally bound to loopback, not the public internet.

## Masterclass tutor

Choose **Masterclass tutor** in the sidebar. This is the expanded curriculum: 693 sections: 139 foundation and Python sections on Day 1, plus 554 sections across Days 2–30. Each later day contains five modules with a topic-dependent 3–8 sections (15–28 sections per day). 135 added sections deepen complex topics without replacing previously published IDs or marking them complete. Simpler topics retain their existing three sections to protect learning history. Every section now includes an individually authored visual flow diagram, three or more explanation steps, worked example, common mistake, practice task with an expected result, teach-back question and interview prompt. Open Masterclass tutor, or choose Open detailed masterclass from Daily lesson. Diagrams are rendered locally and do not need an AI model or the internet. Day 1 includes diagrams, executable Python examples, the original nine kinds of offline simulations plus eight dedicated file-handling labs and seven type-validation labs, eight async-programming labs, eight decorator/streaming labs, nine API-integration labs, nine pytest labs and nine final Python project labs, six module quizzes and six rubric-based practicals. 68 executable Python examples are included in selected future subsections. Later modules contain the overview and as many focused lessons as required by the selected learning objectives, including hands-on exercises in the more complex modules. Later days pair the section tutor with the original daily examples, quizzes, drills and portfolio projects under Daily lesson.

- Approve availability (2, 4 or 8 hours) on the tutor or dashboard. Unavailable days preserve all pending work.
- Mark sections understood only after you can answer the recall question. Cards recur on day 1, 3, 7, 14 and 30 after completion; a missed answer schedules tomorrow. A separate day-level revision feature is available.
- Use the section tree to revisit any topic. Notes, quiz attempts, cursor, practical responses and section completions persist in SQLite.
- **Import prior history**: open Masterclass tutor → Imported history → select your private history JSON. This restores the resume cursor, recorded assessment evidence and revision plan without declaring unverified sections completed. It does not transmit anything externally. Imported history is separate from new quiz submissions. The public source intentionally does not include private records.
- Optional local Ollama is a separate tutor for questions; the course, assessments, labs and answer explanations do not require it.
- The daily roadmap and masterclass section progress are intentionally tracked separately. Day-level completion requires the normal daily tasks and quiz.

## Daily workflow

* Open at around 8:45 AM IST; choose 8h, 4h, 2h or postpone. A new day needs explicit approval. There is no assumed availability. Select Daily lesson → Study, Practice, Quiz, Learning log.
* Tick only study blocks you actually completed. A partial session suggests blocks fitting your time. Progress survives restart; unfinished blocks remain pending. Approval resets by India calendar date and after completing a lesson; you may reapprove if continuing on the same calendar day.
* 8-hour timetable: 09:00 recall (30m), 09:30 theory (90m), 11:00 break, 11:15 coding (75m), 12:30 lunch, 13:30 lab (120m), 15:30 break, 15:45 cases (60m), 16:45 interview (60m), 17:45 assessment (45m). End 18:30.
* Complete all seven blocks and pass the three-question quiz (80% threshold effectively requires 3/3). Progress is self-reported; the app does not claim to measure actual hours or independent skill.
* Smart revision schedules each completed day's three cards. Successful recall follows increments 1, 2, 4, 7, 16 days (= days 1, 3, 7, 14, 30 if on time), then 30-day repeats. Failed recall resets to one day. Delayed reviews shift future dates.
* Interview prep includes 300 prompts (90 short factual questions + 210 explanation/application prompts), expected points, timed self-assessment and saved scores. No professional certification or hiring prediction.
* Practice tab contains two DSA drills and one SQL drill each day, with hints/solutions. Use **SQL fixtures** in the playground to load fictional practice tables.
* Portfolio lab has four guided independent MVPs and 20 checkpoints. The academy includes guides, not four fully implemented applications: building them is part of your study. Use the day-specific exercises and project guides.
* Your notes are saved explicitly. Export a JSON copy from Settings; for exact restore back up the SQLite DB.

## Free local AI tutor (optional, 8 GB RAM)

Install Ollama from https://ollama.com/ (first model download needs internet). Start Ollama, then in Terminal:

```bash
ollama pull qwen2.5:1.5b
```

The default model name is configurable in Settings. Small quantized models are recommended; speed/quality depend on available memory and hardware. A 1.5B model is limited and may hallucinate, so verify output against the preloaded notes. Do not paste employer confidential data. The backend calls only `127.0.0.1:11434`; if unavailable it returns **labeled offline course notes**, never a paid cloud fallback. Tutor requests are independent questions (not persistent multi-turn chat history). The app uses a 2048-token context and short generation budget; model support and quality can vary.

## Notifications

* In Settings enable browser notifications and grant permission. While the app is open, it checks the India-time clock and asks for availability once per day at or after 8:45 AM. If browser tabs are suspended, delivery can be delayed.
* Optional native macOS reminder even when the browser is closed (requires logged-in Mac and timezone set to India):

```bash
./scripts/install-mac-reminder.sh
# remove later:
./scripts/uninstall-mac-reminder.sh
```

Allow system notification permissions if prompted. The reminder does not auto-start a lesson or force the app open. No notification guarantee with Mac powered off, logged out, Focus mode or asleep; launchd may fire on wake. This macOS-specific script requires local verification.

## Safety and data

This is a single-user **local development app**, not a production multi-tenant service. Do not expose it to the network or use it as a hosted code runner. Browser-origin and Host checks restrict external requests. No authentication is provided.

* Python playground executes trusted code with your local account permissions, not in a security sandbox. It requires explicit trust confirmation, uses a temporary working directory, minimal env, a 5-second CPU limit, 15-second wall-clock limit and output bounds. Never execute code from unknown sources. Do not enter secrets.
* JavaScript and TypeScript run in a disposable browser worker, with a runtime timeout; TypeScript transpilation is not a full type checker. Use trusted code; the worker is not a comprehensive security sandbox.
* SQL runs in an in-memory SQLite database, with attachments/extensions blocked and query progress limits. It is discarded after each run. PostgreSQL-specific syntax or advanced framework examples may need a separate environment.
* Some course examples require dependencies, local model, or a separate project. The academy installs FastAPI/Pydantic; LangGraph, cloud SDKs, pgvector, Docker etc. are lab dependencies you install separately when needed.
* SQLite file: `data/academy.sqlite3`. To back up reliably, stop the server with Ctrl+C, copy this file to a safe location, and restore by replacing the database file while server is stopped. JSON export is a readable copy, not an automated restore mechanism.
* No telemetry, remote fonts, paid APIs or cloud deployment are required. Local model/electricity/hardware and any elective lab cloud resources may incur costs. Free does not guarantee availability.

## Developer workflow

```bash
# Backend
.venv/bin/python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000 --reload
# Separate terminal, frontend dev proxy
cd frontend
npm run dev
# Visit http://127.0.0.1:5173
```

Architecture:

```text
React / TypeScript / Vite -> FastAPI (local HTTP) -> SQLite
                                  |-> preloaded curriculum + SQL fixtures
                                  |-> local Ollama (optional)
                                  |-> local Python process / ephemeral SQL
Browser JS/TS worker -> local console output
```

Course data resides in backend/curriculum.txt, backend/drills.txt, backend/fixtures.sql and backend/curriculum.py. Backend uses transactional SQLite storage for progress. Frontend assets are built into frontend/dist and served by the same origin.

## Tests

```bash
./test.sh              # backend unit/integration tests and frontend typecheck/build
cd frontend
npx playwright install chromium
cd ..
./test.sh --browser    # runs against a temporary test DB; stop any server on port 8000 first
```

For a preinstalled Chromium executable, use `CHROMIUM_PATH=/path/to/chromium ./test.sh --browser`. The browser test uses temporary screenshots under /tmp; no real learner DB is touched.

See TEST_REPORT.md for actual verification performed.

Additional offline practice: `project-guides/casebook.md` contains 15 architecture cases and 10 customer decomposition scenarios with rubrics.

See `TEST_REPORT.md` for limits and `preview/dashboard.png` for an actual screenshot.

### Rich masterclass reader
All 693 sections use the same offline lesson-reader structure: local module roadmap, concept and business application context, interactive step diagram, walkthrough, worked example, practice, interview answer reveals, five-question assessment and per-lesson assignment notebook. Each scored attempt and saved assignment persists in SQLite with the existing section ID. Existing Day 1 quizzes and completion controls are unchanged. 126 selected lessons (including the Python modules/package/configuration unit, the eight file-handling lessons, the seven type-validation lessons, the eight async-programming lessons, the eight decorator/streaming lessons, the nine API-integration lessons, the nine pytest lessons, the nine final Python project lessons, and later ML, retrieval, agent and booking-system topics) have additional authored explanations, multi-file examples, comparisons or architecture diagrams as appropriate; imports includes the exact five-question assessment and illustrative ticket-pricing simulator. Other section quizzes are deterministic recall questions built from authored lesson notes and related module answers (not a model-generated or individually authored multiple-choice bank). Existing runnable examples and selected interactive simulations remain available. No paid API or local LLM is required.


### Day 1 Module 5.10 — File handling and data processing

The original combined lesson (ID `1/5.10.1`) is expanded into eight sequential lessons:
1. 5.10.1 File handling fundamentals
2. 5.10.2 Context managers and the with statement
3. 5.10.3 File paths, pathlib and directory management
4. 5.10.4 JSON data processing
5. 5.10.5 CSV and structured data processing
6. 5.10.6 Large files, streaming and memory optimization
7. 5.10.7 PDF and enterprise document extraction
8. 5.10.8 Document ingestion pipeline for RAG

Choose Masterclass tutor → Day 1 → Python fundamentals → 5.10.1, then **Read all 8 lessons** to load the entire unit on one page. Switch back to Single lesson whenever desired. All eight sections have authored explanations, FDE use cases, comparison tables, step diagrams, worked examples and expected output, standalone runnable Python demos, dedicated interactive simulations, interview answers, five authored MCQs and practical assignments (40 questions total). Each section has separate saved notes, quiz attempts, assignments and review status. The original 5.10.1 ID and old stored records are retained; previously saved attempts refer to the prior lesson content, and new sections do not inherit completion. The module contains no mandatory AI model or paid API. Actual PDF extraction with optional pypdf is a separate local exercise; PDF coverage and RAG retrieval playgrounds use synthetic fixtures, not OCR or live model inference.


### Day 1 Module 5.11 — Type hints, Pydantic and runtime validation

This expands the existing `1/5.11.1` into seven lessons: annotations/function contracts, collections and optionality, dataclasses and protocols, Pydantic BaseModel, strict types and custom validators, nested models/serialization, and FastAPI/AI output validation. Choose Day 1 → Python fundamentals → 5.11.1 → **Read all 7 lessons**. Each lesson has worked Python examples, a comparison table, visual walkthrough, dedicated simulator, five authored questions, interview answers and independently saved practice. The code runs on Python 3.11+ and Pydantic v2 (explicitly declared in backend/requirements.txt). After pulling, install updated backend requirements in the existing virtual environment, rebuild the frontend and restart. The UI playgrounds are conceptual simulations; actual Pydantic validation and FastAPI TestClient examples run in the trusted Python code playground. No external AI provider is required. The illustrative API omits real authentication/persistence and is not production-ready.


### Day 1 Module 5.12 — Async programming and concurrency

The existing `1/5.12.1` expands into eight lessons: sync vs async I/O, coroutines/event loop, tasks and gather, HTTPX AsyncClient and mocks, TaskGroup and partial results, timeouts/cancellation/retries, semaphores/backpressure, and async FastAPI multi-provider orchestration. Choose **Masterclass tutor → Day 1 → 5.12.1 → Read all 8 lessons**. Each includes visual steps, four teaching blocks, a runnable Python example, a dedicated simulator, five authored questions, interviews and saved assignment. The examples use Python 3.11+ and existing FastAPI, Pydantic and HTTPX dependencies; no model or external network is needed. Browser labs illustrate idealized behavior, not real timing. The test endpoint is educational and deliberately omits production auth, persistence, overall SLA, global quotas and actual providers. Existing section IDs and stored study evidence are not rewritten. Pull, rebuild the frontend, and restart.

### Day 1 Module 5.13 — Decorators, generators, and streaming

The original `1/5.13.1` expands into eight focused lessons: higher-order functions/closures, decorators/wraps, parameterized and stacked decorators, trusted authorization and bounded async retry, the iterator protocol, lazy generators/batching, async generators/cleanup, and FastAPI SSE/React consumption. Choose **Masterclass tutor → Day 1 → 5.13.1 → Read all 8 lessons**. Every lesson has authored diagrams, runnable Python, a dedicated offline simulation, five knowledge questions, interviews and saved assignments. No new dependency or paid model is required. SSE examples use synthetic text fragments with typed token/done/stream_error events, and a separate illustrative React EventSource component. TestClient tests response content, not incremental network timing. Auth, retries, billing and streaming examples are educational, not production security or provider integrations; production needs verified identity and resource policy, idempotency, bounded resources, privacy and deployment streaming tests. Pull, rebuild the frontend and restart. Existing section IDs and progress are preserved.

### Day 1 Module 5.14 — API integration and adapters

The original `1/5.14.1` expands into nine lessons: REST and request anatomy, HTTP methods/status/idempotency, HTTPX/Requests boundaries, authentication and secrets, provider adapters, optional local Ollama, signed webhook inboxes, pagination/retries, and FastAPI enterprise integration. Choose **Masterclass tutor → Day 1 → 5.14.1 → Read all 9 lessons**. Each has diagrams, runnable Python, a dedicated offline simulator, five authored questions, interview answers and saved assignments. All examples use existing dependencies and synthetic fixtures; no real model, CRM, payment or webhook endpoint is contacted. Live Ollama is optional using an already installed model and fixed loopback endpoint. The webhook fixture verifies real HMAC and SQLite atomic local deduplication, but lacks production timestamp/replay policy and durable on-disk storage; the capstone demonstrates contracts and failure policy without real identity/tenant authorization or business writes. Pull, rebuild frontend and restart. Prior section IDs and progress remain unchanged.

### Day 1 Module 5.15 — Python unit testing and pytest

The original `1/5.15.1` expands into nine lessons: pytest and AAA, parameterization/exception tests, fixtures with temporary SQLite, fakes/mocks/monkeypatch, FastAPI test client and overrides, async tests/cleanup, AI evaluation with golden datasets, regression/TDD/coverage, and an enterprise integration capstone. Choose **Masterclass tutor → Day 1 → 5.15.1 → Read all 9 lessons**. Each includes authored explanations, visuals, comparisons, a dedicated offline simulation, five knowledge checks, interview answers, saved assignment and actual runnable pytest examples. Nine real test files under `labs/pytest_masterclass/` contain 48 cases. The playground executes the exact file in a temporary directory and checks real collection/pass counts and pytest exit status; it is not a fake green report.

Existing installations must update the local virtual environment with the new lightweight test libraries:

```bash
git pull origin main
.venv/bin/python -m pip install -r backend/requirements.txt
(cd frontend && npm run build)
./start.sh 8001
```

Run only the teaching tests (offline after installation):

```bash
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 .venv/bin/python -m pytest -p pytest_asyncio.plugin -q labs/pytest_masterclass
```

`./test.sh` also runs the teaching suite. Coverage is optional: install pytest-cov separately and use `pytest --cov --cov-branch` for analysis; no coverage threshold is claimed. The tests use synthetic identities/provider fixtures and temporary DBs. They do not prove actual model quality or production auth/security, and no actual customer data is sent externally. Existing IDs and progress are retained.

### Module 5.16 — Final Python project and teach-back

Open **Masterclass tutor → Day 1 → 5.16.1 → Read all 9 lessons**. Build the offline-first invoice review assistant, then practice discovery, validation, deterministic rules, provider adapters, SQLite, async workflows, FastAPI/SSE, pytest, customer KPIs and final teach-back. Nine independent offline simulations, 45 authored knowledge checks, runnable project examples, complete readable source and saved assignments require no local model. The original section ID and stored progress remain intact.

The actual project lives in [labs/invoice_review](labs/invoice_review/README.md). Run from the repository root after setup:

```bash
.venv/bin/python -m labs.invoice_review demo
.venv/bin/python -m labs.invoice_review serve --port 8010
# Open http://127.0.0.1:8010/docs
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 .venv/bin/python -m pytest -p pytest_asyncio.plugin -q labs/invoice_review/test_project.py
```

Keep the lab database separate from Academy progress. Synthetic data and fixed demo identities only; suggestions never authorize payment. The optional Ollama adapter requires a verified installed local-only model and is not needed for any test. See the lab README for limitations.

### Day 2, Module 1 — Functions, scope and reusable contracts

Open **Masterclass tutor → Day 2 → Module 1 → Read all 5 lessons**. The five existing IDs now have detailed visual instruction, actual standalone Python examples, five offline simulations, 25 authored knowledge checks, interview answers and independent saved assignments. Cover explicit contracts, positional/keyword-only arguments, mutable defaults, pure functions, variadic forwarding, LEGB, closures and late binding. No new sections or dependencies; existing progress remains intact.

Source and command instructions: [labs/function_contracts](labs/function_contracts/README.md). Run all five examples separately or in the trusted playground. Run the lesson tests with `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 .venv/bin/python -m pytest -q labs/function_contracts/test_lessons.py`. For focused browser checks use `FDE_BROWSER_MODULE=2.1 TEST_PORT=8001 ./test.sh --browser`.

### Day 2, Module 2 — OOP classes, objects, self and constructors

Open **Masterclass tutor → Day 2 → Module 2 → Read all 4 lessons**. The four existing IDs now contain detailed visual instruction, actual runnable Ticket examples, four offline simulations, 20 authored knowledge checks, interview answers and saved assignments. Study class/instance identity, validated constructors, method binding, class/instance attributes and managed properties. No new sections or dependencies. All examples are synthetic, in-memory educational classes rather than production authorization or persistence.

Complete source and instructions: [labs/oop_classes](labs/oop_classes/README.md). Run `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 .venv/bin/python -m pytest -q labs/oop_classes/test_lessons.py` for real Python behavior tests or `FDE_BROWSER_MODULE=2.2 TEST_PORT=8001 ./test.sh --browser` for the focused browser regression.

## Day 2 Module 3 — Four OOP pillars and composition

Open **Masterclass tutor → Day 2 → Module 3 → Read all 6 lessons**. The six original sections retain their IDs and now include authored diagrams, explanations, 30 quiz questions, six executable Python examples, six offline simulations and individualized interview and practice tasks. Develop ticket lifecycle invariants, interchangeable providers, inheritance and MRO, structural protocols, and memory/SQLite repository adapters. No new dependencies or changes to the progress schema.

Source and commands: [labs/oop_pillars](labs/oop_pillars/README.md). Execute the examples and run `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 .venv/bin/python -m pytest -q labs/oop_pillars/test_lessons.py`. Focused browser check: `FDE_BROWSER_MODULE=2.3 TEST_PORT=8001 ./test.sh --browser`.

## Day 2 Module 4 — Dataclasses, type hints and runtime validation

Open **Masterclass tutor → Day 2 → Module 4 → Read all 5 lessons**. The five original sections retain their IDs and now include authored diagrams, detailed instruction, 25 quiz questions, five runnable examples, five offline simulations and individual interview/practice tasks. Learn generated dataclass methods, fresh list defaults, post-init validation, frozen records, type annotations versus runtime checks, nullable/union/generic types, and Pydantic v2 field/model validation for nested invoice data. No new dependencies or changes to the progress schema.

Source and commands: [labs/data_contracts](labs/data_contracts/README.md). Run `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 .venv/bin/python -m pytest -q labs/data_contracts/test_lessons.py` for the Python behavior tests, or `FDE_BROWSER_MODULE=2.4 TEST_PORT=8001 ./test.sh --browser` for the focused browser check.

## Day 2 Module 5 — Generators, decorators, SOLID and dependency injection

Open **Masterclass tutor → Day 2 → Module 5 → Read all 8 lessons**. The eight original sections retain their IDs and now include full diagrams, detailed explanations, 40 authored quiz questions, eight standalone runnable examples, eight interactive simulations and individual interview/practice tasks. Work from pull-based generators and outcome decorators to all five SOLID principles, signature-aware wrappers, parser-registry extension, contract testing and a small scoped sequential review project. No new dependencies or progress schema changes.

Source and commands: [labs/clean_pipeline](labs/clean_pipeline/README.md). Run `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 .venv/bin/python -m pytest -q labs/clean_pipeline/test_lessons.py` or `FDE_BROWSER_MODULE=2.5 TEST_PORT=8001 ./test.sh --browser` for the focused browser check.


## Day 3 Module 1 — Exceptions and control flow

Open **Masterclass tutor → Day 3 → Module 1 → Read all 4 lessons**. All four existing titles and IDs remain unchanged. Learn narrow exception handlers and record-level review, try/except/else/finally, propagation and owned-resource cleanup, exception chaining and a practical service-boundary error taxonomy. Four runnable Python examples, four offline concept simulations, 20 authored quiz questions, 16 interview Q&A, diagrams and assignments. No additional dependency or paid API.

Source and commands: [labs/exception_flow](labs/exception_flow/README.md). Run `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 .venv/bin/python -m pytest -q labs/exception_flow/test_lessons.py` for the behavior tests, or `FDE_BROWSER_MODULE=3.1 TEST_PORT=8001 ./test.sh --browser` with Playwright Chromium for focused interactive tests.


## Day 3 Module 2 — Custom errors, logs and validation

Open **Masterclass tutor → Day 3 → Module 2 → Read all 3 lessons**. Preserves all three existing lesson titles and IDs. Learn domain errors, validation and safe ticket replies; strict Pydantic invoice fields, exact cents, and state-transition conflicts; structured JSON retrieval events with controlled metadata, trusted correlation IDs and elapsed time. Three runnable examples, three offline concept simulations, 15 authored questions, 12 interview Q&A, diagrams and assignments. No new dependencies or mandatory paid APIs.

Source and commands: [labs/validation_logging](labs/validation_logging/README.md). Run `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 .venv/bin/python -m pytest -q labs/validation_logging/test_lessons.py` for behavior tests, or `FDE_BROWSER_MODULE=3.2 TEST_PORT=8001 ./test.sh --browser` with Chromium for focused interactions.


## Day 3 Module 3 — Async, concurrency and parallelism

Open **Masterclass tutor → Day 3 → Module 3 → Read all 6 lessons**. The six existing section IDs and titles are unchanged. Learn sequential vs overlapping I/O, coroutine creation and scheduling, semaphore admission and memory limits, gather vs TaskGroup ownership, cooperative cancellation and timeout cleanup, threads vs spawned processes. Six runnable examples, six local concept simulations, 30 authored questions, 24 interview Q&A, diagrams and assignments. No new dependencies; Python 3.11+ (already required).

Source and commands: [labs/concurrent_workflows](labs/concurrent_workflows/README.md). Run `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 .venv/bin/python -m pytest -q labs/concurrent_workflows/test_lessons.py` for behavioral tests, or `FDE_BROWSER_MODULE=3.3 TEST_PORT=8001 ./test.sh --browser` with Chromium for focused interactive tests.


### Day 3 Module 4 — Retry, timeout and idempotency

All five existing lessons now include detailed explanations, diagrams, exact runnable Python sources, five offline interactive simulations, 25 authored quiz questions, interview answer reveals and assignments. Study safe retry classification, cooperative timeouts, stable idempotency keys, capped exponential jitter, deadline budgets, atomic SQLite reservations, request hashing and remote reconciliation. IDs remain unchanged for progress persistence. See [labs/reliable_operations](labs/reliable_operations/README.md). No paid API or model needed. Run `./test.sh`, or `FDE_BROWSER_MODULE=3.4 TEST_PORT=8001 ./test.sh --browser` with installed Chromium.


### Day 3 Module 5 — Testing: unit, integration and regression

All five existing lessons include detailed explanations, diagrams, runnable testing examples, offline interactive playgrounds, 25 authored quiz questions, 20 interview Q&As and assignments. Study AAA, boundary regression, dependency injection, mocked exceptions and interaction assertions, real in-process FastAPI/SQLite integration, pytest fixtures/parametrization/isolation, and safe failure-path assertions. The lab executes actual tests and inspects real disposable SQLite state; no paid API, customer database or LLM required. See [labs/testing_reliability](labs/testing_reliability/README.md). Full regression: `./test.sh`; with installed Chromium: `FDE_BROWSER_MODULE=3.5 TEST_PORT=8001 ./test.sh --browser`.


### Day 4 Module 1 — HTTP, REST and API contracts

The four existing lessons now contain detailed diagrams, runnable examples, interactive playgrounds, 20 authored quiz questions, 16 interview Q&As and assignments: HTTP request/response structure and failure categories, CRUD resource semantics, versioned JSON and paginated contracts, and conditional requests with ETags. Examples run locally with MockTransport or in-process FastAPI ASGITransport; no paid API or external service. See [labs/http_contracts](labs/http_contracts/README.md). Full regression: `./test.sh`; with Chromium installed: `FDE_BROWSER_MODULE=4.1 TEST_PORT=8001 ./test.sh --browser`.
