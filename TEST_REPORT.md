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
