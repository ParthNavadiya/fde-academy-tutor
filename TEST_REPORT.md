# Verification report

Tested in a Linux development environment, with a temporary SQLite database, Python 3.12, Node 24, and headless Chromium. No paid service required.

- 17 API/curriculum/example unit and integration tests: PASS.
- 8 standard-library practical/lab tests: PASS.
- TypeScript type checking and Vite production build: PASS.
- Browser smoke flow: PASS — private history fixture import, resume, KPI calculator, approval, section completion, module quiz, Python/JS/TS playgrounds, daily quiz and completion, saved notes after reload, portfolio milestone, theme, responsive/mobile navigation.
- No live Ollama model, macOS launchd, hardware/RAM benchmark or actual Mac installation tested here. Offline fallback is covered by automated tests.
- Build emits a chunk-size warning for the lazy-loaded TypeScript compiler (~3.6 MB uncompressed). It is not needed for ordinary study.
- Day-level progress and section-level progress are separate; past assessments are imported as evidence, not silently marked as completed.
- Python playground runs explicitly trusted source under local user permissions, not a sandbox. Bind to loopback only.

Reproduce: `./setup.sh && ./test.sh`. For Chromium smoke tests: `cd frontend && npx playwright install chromium && cd .. && ./test.sh --browser`. On macOS test reminders only after granting permissions.

## Alternate-port and startup recovery regression
- 18 API/curriculum/example tests and 8 lab tests passed (26 total).
- Built the production frontend and ran the full headless Chromium smoke test on port 8001: passed.
- Same-origin requests on alternate loopback ports work; mismatched origins remain rejected.
- Added a visible HTML loading/error recovery screen, React runtime error boundary, no-cache HTML, and configurable start port. Embedded browser behavior on the learner's Mac was not directly tested.

## Detailed lesson reader
- All 233 section IDs have a matching individually authored diagram, walkthrough, common mistake and practice check, validated at course load and by the curriculum test.
- Existing section IDs, learning evidence and SQLite schema are unchanged.
- Diagrams use responsive HTML/CSS and require neither an external image service nor a local model.
- 26 automated tests, production type check/build and full Chromium smoke flow on port 8001: PASS. New browser checks cover visual lesson content, collapsible practice check, navigation between Daily lesson and Masterclass tutor, and Day 30 reading.

## Multi-section curriculum expansion (Days 2–30)
- 523 total sections: 88 unchanged Day 1 sections and 435 later sections (15 per day, three per module). Added 290 unique section IDs with topic-specific visual diagrams, walkthroughs, examples, practice checks, and interview answers.
- Curriculum assertions cover every module's three distinct IDs/titles and detailed content. Original IDs remain valid; completion and notes persist while new sections start incomplete.
- 14 additional self-contained Python examples execute successfully without optional model or network.
- 20 API/curriculum/example tests plus 8 lab tests (28 total): PASS.
- TypeScript type check, Vite build and full Chromium browser smoke flow on port 8001: PASS. Sequential navigation across Day 30 subsections and module boundaries, Day 2 code example, 15 visible section entries, earlier history import/approval/progress and main app workflows verified.

## Topic-dependent curriculum depth
- 642 total sections: 119 new topic-specific lessons across 88 later modules. Day 1 and all 523 prior section IDs remain intact; 57 simpler modules retain three sections, while 88 expanded modules contain 4–8 sections.
- Curriculum validation checks contiguous IDs, distinct lesson topics and unique walkthroughs; no fixed three-section limit. The dashboard reader displays day totals and module counts.
- Added 11 self-contained runnable Python examples (25 total in future lessons), including closures, decorators, async task groups, SQL reservation guards, ML metrics, attention, lexical retrieval and bounded agent simulation. All examples passed execution tests.
- Final validation: 20 API/curriculum/example tests plus 8 lab tests, production TypeScript/Vite build, and full Chromium browser smoke flow on port 8001 all passed. Browser test asserts Day 2's five unequal module depths, 28 entries, navigation through subsections 1.4 and 1.5 then the next module; Day 30's short review path still works.

## Unified visual masterclass reader
- All 642 section IDs have a structured offline lesson reader, interactive walkthrough, interview prompts, assignment notebook and a five-question assessment (3,210 questions total). Existing authored notes and module summaries underpin generated recall assessments; 13 selected lessons have additional hand-authored long-form supplements, not 642 newly written transcripts.
- 22 API/curriculum/example tests plus 8 lab tests (30 total): PASS. Production TypeScript check and Vite build: PASS, with an existing large TypeScript compiler chunk warning.
- Headless Chromium smoke flow on port 8001: PASS, including chat-style Python imports example, interactive ticket pricing, scored assessment, assignment persistence, future-day navigation, history import, approval, existing playgrounds, light theme and mobile navigation. The learner's physical MacBook was not directly tested.

## Module 5.10 — complete file handling unit and whole-unit reader
- All 8 lessons have original detailed content, comparisons, interactive visual steps, dedicated offline labs, 5 authored knowledge questions, interview answers, assignments, and standalone executable Python examples. Curriculum total: 649 sections (95 Day 1, 554 later); 7 new IDs; 5.10.1 retained. No new mandatory ML/PDF dependencies.
- 24 API/curriculum/example tests and 8 lab tests (32 total): PASS. Tests exercise the eight runnable examples through the actual trusted-code API and compare exact expected output, validate the expanded sequence, and verify independent stored scores and work.
- Production TypeScript and Vite build: PASS (existing large TypeScript compiler chunk warning).
- PDF/OCR and RAG labs are synthetic simulations, not claims of actual OCR or semantic embedding retrieval; optional local pypdf example requires an approved sample PDF and optional dependency.
- Full headless Chromium browser regression on port 8001: PASS. Verified all eight lesson panels load, independent radio groups and scores, per-lesson assignment/notes/completion, append/exclusive-create, exception cleanup, traversal rejection, JSON syntax/schema errors, CSV duplicates, streaming chunk counts, PDF review coverage, tenant-filtered retrieval and abstention, transition to 5.11.1, and earlier daily lesson/playground/portfolio/navigation flows. The learner's physical MacBook was not directly tested.

## Module 5.11 — Type hints, Pydantic and runtime validation
- Seven hand-authored sections, with 35 authored knowledge checks, standalone Python examples, interview answers, assignments and dedicated interactive browser labs. Total: 655 sections (101 Day 1, 554 later); existing 5.11.1 retained and six new section IDs.
- 26 API/curriculum/example tests and 8 lab tests (34 total): PASS. All seven executable examples passed exact output checks through the trusted Python playground, including actual Pydantic v2 validation and FastAPI TestClient responses.
- TypeScript type check and Vite production build: PASS (existing large TypeScript compiler chunk warning).
- Full Chromium browser regression on port 8001: PASS. Verified seven whole-unit panels, dedicated simulators, independent scores and saved assignment, navigation to 5.12.1, and previous learning/application workflows. The browser labs simulate core concepts, while the runnable Python examples execute the actual libraries. No paid API or model needed; the example FastAPI service demonstrates validation, not production authentication or persistence. The learner's physical MacBook was not directly tested.

## Module 5.12 — Async programming and concurrency
- Eight hand-authored lessons, 40 authored knowledge checks, standalone Python examples, visual walkthroughs, interview answers, practical assignments and eight offline simulators. Total: 662 sections (108 Day 1, 554 later); original 5.12.1 retained and seven new IDs.
- 28 API/curriculum/example tests and 8 lab tests (36 total): PASS. All eight examples passed exact expected-output checks through the trusted Python playground; actual HTTPX MockTransport, TaskGroup cancellation, timeout cleanup, bounded concurrency and FastAPI TestClient scenarios verified. Extra assertions verify invalid/slow/disagreeing sources return review_required and no selected priority, total upstream failure returns 503, and invalid input returns 422.
- TypeScript check and Vite production build: PASS (existing large TypeScript compiler chunk warning).
- Full Chromium regression on port 8001: PASS. Verified all eight panels, timeline/dependency, coroutine steps, completion vs input order, HTTP errors, partial results, cancellation, wave/cap simulations, review/503/422 status, assessment and assignment persistence, transition to 5.13.1, and previous application workflows. Browser simulations use idealized timings; the runnable examples exercise real Python libraries and synthetic providers without actual model/network calls. Production auth, persistence, global quotas and overall SLA are not included in the demo endpoint. The learner's physical MacBook was not directly tested.

## Module 5.13 — Decorators, generators, and streaming
- Eight authored lessons, 40 knowledge questions, eight offline browser simulations, executable Python, supporting React EventSource component, interview answers and assignments. Total: 669 sections (115 Day 1, 554 later). Original 5.13.1 retained; seven new IDs; no new mandatory dependencies.
- 30 API/curriculum/example tests and 8 lab tests (38 total): PASS. All eight examples also executed independently. Trusted code checks verify expected output, bounded retry exhaustion, permission and cancellation propagation, invalid retry/batch sizes, shorter final batch, SSE content type/framing/sequences, no done after failure, 422 preflight and deterministic provider close when iteration stops early.
- TypeScript check and Vite production build: PASS (existing large TypeScript compiler chunk warning). The React EventSource teaching snippet passed a separate strict TypeScript check.
- SSE TestClient checks buffered event bodies and generator semantics rather than actual real-time first-token delivery. All model fragments, authorization roles, and retries are synthetic educational examples; real auth, persistence, privacy controls, provider integrations and network/proxy streaming validation are separate production requirements. The learner's physical MacBook was not directly tested.
- Full headless Chromium browser regression on port 8001: PASS. Verified eight whole-unit panels, closure counters, wrapper metadata/failure, stack order, retry policy, iterator exhaustion, bounded batch totals, early async generator close, SSE success/failure/invalid-input simulation, independent assessment/assignment, transition to 5.14.1 and previous learning workflows. The restored temporary Chromium executable is not part of the repository.

## Module 5.14 — Python API integration and adapters
- Nine hand-authored lessons, 45 knowledge questions, nine offline simulators, standalone Python examples, visual walkthroughs, interview answer banks and practical assignments. Total: 677 sections (123 Day 1, 554 later); original 5.14.1 retained, eight new IDs. No new mandatory dependencies.
- 32 API/curriculum/example tests and 8 lab tests (40 total): PASS. All nine examples individually executed and tested through the trusted-code API. Additional assertions cover unsupported CRM status, mismatched IDs, wrong types, signed webhook tampering and conflicting events, invalid payloads, on-disk inbox deduplication after reopen, atomic rollback, repeated cursors and page exhaustion, and six triage outcomes with strict ID validation. Previous progress and independent assessment/assignment persistence verified.
- TypeScript type check and Vite production build: PASS (existing large TypeScript compiler chunk warning).
- Full headless Chromium browser regression on port 8001: PASS after correcting an ambiguous test selector to scope it to the lab. Verified all nine panels, HTTP request/CRUD flow, auth, schema failures, provider mapping, Ollama mock replies, webhook inbox states, pagination, triage review/502/422 outcomes, independent saved assessment and assignment, transition to 5.15.1, and earlier application workflows.
- All required examples use synthetic providers, not live APIs. The webhook sample uses an in-memory SQLite database (on-disk deduplication separately tested), synthetic HMAC format and no timestamp-based replay control. The capstone has no real authorization, persistent business effects or production quota controls. The optional actual Ollama service and the learner's physical MacBook were not tested.

## Module 5.15 — Python unit testing and pytest
- Nine authored lessons, 45 unique knowledge questions, nine browser simulations, detailed diagrams, interview answers and per-lesson assignments. Total curriculum: 685 sections (131 Day 1, 554 later); original 5.15.1 retained and eight new IDs. Added lightweight pytest and pytest-asyncio dependencies; no new model, paid API or live provider required.
- 34 API/curriculum/example tests, 8 prior lab tests and 48 actual pytest teaching cases (90 automated cases total): PASS. Tested on Python 3.12.16, pytest 8.4.2 and pytest-asyncio 1.5.0. All nine lesson files match the embedded runnable source and execute through the trusted-code API with actual collected/passed counts and exit status. An intentionally false assertion returns ok=false. The final readable-source/quiz-order revision passed all three targeted curriculum/runner/persistence tests sequentially; one earlier concurrent run hit the existing 8-second playground timeout while the frontend build was active, so the limit was retained and the isolated retest passed.
- Deliberate mutations tested in disposable copies: changing >= to > produced 1 failed, 6 passed (5000-cent boundary); removing the sensitivity guard produced 2 failed, 4 passed. Baseline source was not modified. No actual AI-quality measurement or coverage threshold claimed.
- Production TypeScript and Vite build: PASS (existing large TypeScript compiler chunk warning). FastAPI TestClient emits a Starlette/httpx deprecation warning under the installed environment; tests passed without changing its existing adapter.
- Full headless Chromium regression on port 8001: PASS. Verified all nine lesson panels, assert and boundary failure, fixture isolation, mock timeout and ID mismatch, HTTP authorization/validation, unawaited interaction and cleanup, evaluation metrics and undefined precision, regression red/green, capstone no-call and review behaviors, independent quiz and assignment persistence, next section 5.16.1, plus all prior application workflows.
- Capstone tests use a synthetic identity and a mocked CRM/model. They exercise request and response contracts, tenant/ID boundary and no-model-call policy, not production authentication, real service integration, or live model quality. SQLite tests use temporary databases. The learner's physical MacBook was not directly tested.

## Module 5.16 — Final Python project and teach-back
- Nine authored lessons, 45 knowledge checks, nine offline conceptual simulations, visual walkthroughs, interview answers, per-lesson assignments and complete source in `labs/invoice_review/`. Total: 693 sections (139 Day 1, 554 later); original 5.16.1 retained, eight new IDs, no new mandatory packages or model.
- All nine runnable lesson demos passed independently and through the actual trusted-code API. Tested that embedded source matches the project files, including the real 11-case pytest subset and full demo with three saved reviews. The separate project CLI demo validated routine, deterministic mismatch, fake urgent classification and identical replay.
- 36 API/curriculum/example tests, 8 prior lab tests and 83 pytest cases (48 previous plus 35 new; 127 unique automated Python cases). First regression run passed 35 of 36 API tests; an unchanged Module 5.15.5 pytest example exceeded the 8-second wall limit. Increased trusted Python wall time to 15 seconds while retaining 5-second CPU and file/output limits; the previously failed nine-lesson test and both new curriculum/project tests passed sequentially on the retest. All 8 prior lab tests and all 83 pytest cases passed.
- Project pytest tests exercise strict input, integer arithmetic and threshold boundaries, bounded file input and generators, SQLite durability, scoped uniqueness and conflicts, real concurrent inserts, denied-request no-call, replay, malformed proposal, timeout, cancellation, bounded concurrency, mock Ollama HTTP mapping, API access/status and saved-result SSE framing.
- Synthetic sample data and demo identity only; no payment or approval endpoint, real security claims, actual LLM-quality measurement or KPI savings claims. The optional installed local-only Ollama model, production identity, real customer systems, real-time network streaming, fleet concurrency and learner's physical MacBook were not tested. The default fake provider checks an illustrative keyword; the local model adapter is tested with HTTPX mock transport, not actual model inference. SQLite lab files are separate from Academy progress. A committed review can survive cancellation during a threaded save; replay checks saved state.
- TypeScript and Vite production build: PASS (existing large TypeScript compiler chunk warning). FastAPI TestClient emitted the existing Starlette/httpx deprecation warning. npm also warned about the environment's proxy configuration.
- Focused Chromium regression for Module 5.16 on port 8001: PASS after adding headless GPU-disable launch flags and correcting the scoped dropdown-label selector. Verified all nine panels and assessments loaded, all simulators, replay/conflict/other tenant, rejected and timed-out provider, SSE event contract, red/green boundary test, KPI calculations, independent score and assignment saving, and navigation to Day 2. No page errors were observed. Full legacy browser regression did not finish in this environment (headless startup/screenshot stalls); the full suite remains in `tests/browser.mjs`. Focused mode: `FDE_BROWSER_MODULE=5.16 TEST_PORT=8001 ./test.sh --browser`. The restored browser executable is not part of the repository.
