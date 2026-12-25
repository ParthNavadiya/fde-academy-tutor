# Module 5.16 — Invoice review assistant

A complete educational FDE integration project, not an invoice payment system.
Python 3.11+, the repository's existing dependencies, SQLite and optionally an installed local-only Ollama model. Default provider is a deterministic fake; no paid API and no model download.

## Run from repository root

After `./setup.sh`:

```bash
.venv/bin/python -m labs.invoice_review --db data/invoice-review.sqlite3 demo
.venv/bin/python -m labs.invoice_review --db data/invoice-review.sqlite3 review --file labs/invoice_review/sample.json
.venv/bin/python -m labs.invoice_review --db data/invoice-review.sqlite3 serve --port 8010
```

Open http://127.0.0.1:8010/docs. In a second Terminal:

```bash
curl -H 'X-Demo-Token: demo-a' http://127.0.0.1:8010/reviews/INV-101
curl -H 'X-Demo-Token: demo-a' -H 'Content-Type: application/json' \
  --data-binary @labs/invoice_review/sample.json http://127.0.0.1:8010/review
curl -N -H 'X-Demo-Token: demo-a' http://127.0.0.1:8010/reviews/INV-101/events
```

A fresh demo saves three distinct reviews: routine suggested, mismatch review_required/skipped, urgent review_required/ok; then replays the first. Existing unrelated rows change the count. For JSON Lines input use `batch --file PATH`; at most 100 physical lines, 64 KB per line, one invoice per nonblank line. Earlier valid rows remain committed if a later row fails. Use separate lab DB files for experiments. Never delete or reuse your academy progress database.

## Architecture

```text
Synthetic JSON -> strict Invoice -> pure deterministic checks
                                        |
         tenant check + saved replay ---+
                                        |
                   flags present? -- yes -> review_required
                         no
                         v
               Adviser interface (fake / local model)
                         |
               validate proposal / failure -> safe review policy
                         |
               SQLite per (tenant, invoice_id) -> JSON or saved SSE
```

| File | Responsibility |
|---|---|
| domain.py | Strict input/output contracts |
| ingest.py | Bounded file reader and lazy JSONL generator |
| rules.py | Integer paise calculation and policy |
| providers.py | Protocol, fake and opt-in Ollama adapter |
| store.py | Parameterized SQLite queries and idempotent transaction |
| service.py | Async orchestration, timeout and bounded concurrency |
| api.py | FastAPI routes, demo access policy, saved-result events |
| __main__.py | CLI demo, review, batch and loopback server |
| test_project.py | 35 real pytest cases with temporary DBs and fake/mock providers |

## Tests

```bash
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 .venv/bin/python -m pytest -p pytest_asyncio.plugin -q labs/invoice_review/test_project.py
./test.sh
```

In Masterclass tutor, choose Day 1 module 5.16 and **Read all 9 lessons**. Trusted code playground reconstructs exact lab files in a disposable directory. Section 8 runs a real 11-case subset; the full project test command runs all 35. Browser controls illustrate outcomes and are labeled simulations.

## Optional local AI

Default is the fake provider. If Ollama is already installed and running locally with a verified installed local-only small model on your 8 GB Mac, you may opt in using a separate database. Replace MODEL with the installed name:

```bash
.venv/bin/python -m labs.invoice_review --db data/invoice-ollama.sqlite3 --ollama-model MODEL demo
```

Do not send real invoice notes, credentials or employer data. Loopback plus rejected common cloud suffixes does not by itself guarantee a server will never proxy externally; ensure Ollama and model are configured local-only. Model summaries are untrusted, not financial evidence. No actual model quality has been evaluated.

## Limits before customer deployment

- INR integer paise only; toy threshold (₹1000), no tax/discount/currency conversion, real OCR or payment. No approval route.
- Fixed demo tokens are not production auth; CLI trusts the operator. Real identity/authorization, audit, encryption, retention, rate/request-body limits, privacy controls and verified model evaluation are required.
- Semaphore limits in-flight review work per process, not fleet-wide and not caller queue waiting; provider timeout does not bound entire request. Cancellation during threaded storage may still commit, so check saved state before retry. Separate processes or slots can duplicate inference, but database uniqueness prevents duplicate stored records; changed content conflicts.
- A strict schema guards response shape, not truth or prompt injection. A model cannot override deterministic flags. Automatic action remains out of scope.
- SSE sends already persisted review then done, not live LLM tokens. TestClient verifies event framing, not proxy latency.
- Customer KPIs are illustrative arithmetic, not measured savings. Validate against agreed pilot baseline before rollout.
