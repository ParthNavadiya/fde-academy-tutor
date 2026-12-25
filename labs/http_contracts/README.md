# Day 4 Module 1 — HTTP, REST and API contracts

Open **Masterclass tutor → Day 4 → Module 1 → Read all 4 lessons**.

```bash
for n in 1 2 3 4; do
  .venv/bin/python -m labs.http_contracts.lesson_$n
done
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 .venv/bin/python -m pytest -q labs/http_contracts/test_lessons.py
```

| Lesson | Executable example |
|---|---|
| 1 | Inspect real httpx request/response objects with fake MockTransport; HTTP vs transport errors |
| 2 | Actual FastAPI ASGI CRUD (GET, POST, PUT, PATCH, DELETE), strict validation, Location and empty 204 |
| 3 | Versioned Pydantic contracts, offset pagination, media-type/JSON validation, correlation IDs |
| 4 | ETag validators, If-Match/If-None-Match, 304/412/428, two clients with stale updates |

All examples use installed Python 3.11+ dependencies without external calls, API keys or customer data. MockTransport and ASGITransport avoid real socket/TLS testing. The demo routes use disposable in-memory state, no production authentication, request-size/rate limiting, persistent storage or full content negotiation. Known contract errors have a structured envelope; not every framework or infrastructure error uses it. ETag lab covers one fixed resource and representation within one app lifetime, strong and weak entity tags and lists with wildcard, not full conditional dates/ranges or caching. Actual persistence requires atomic compare-and-update across workers. PUT transforms the submitted memo into a resource representation with server-managed fields, so the next ETag is retrieved with GET. These are teaching APIs, not a production service.

References: [RFC 9110 HTTP Semantics](https://www.rfc-editor.org/rfc/rfc9110.html), [RFC 5789 PATCH](https://www.rfc-editor.org/rfc/rfc5789.html), [RFC 6585 428 and 429](https://www.rfc-editor.org/rfc/rfc6585.html).

Full regression: `./test.sh`. With Playwright Chromium installed, focused browser: `FDE_BROWSER_MODULE=4.1 TEST_PORT=8001 ./test.sh --browser`.
