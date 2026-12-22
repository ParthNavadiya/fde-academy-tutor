# FDE architecture and customer interview casebook
Use after the relevant course lesson. Spend 20 minutes on a first solution, 10 minutes on trade-offs and 5 minutes on verification. All cases are fictional; state assumptions and measure with synthetic fixtures. Draw actors → APIs → persistence → integrations → failure paths. Start simple; explain why extra components are necessary.

## 15 system design cases
| # | Problem | Expected discussion and validation |
|---|---|---|
| 1 | Enterprise document search for 1,000 employees | Tenant/document ACL at retrieval, ingestion workers, metadata, chunking, retrieval benchmark, citations, no-answer fallback, load test. |
| 2 | Support queue with 10,000 daily tickets | Classify, deduplicate, retrieve policy, human approval, queue/worker, SLA rules, p95 and assignment accuracy. |
| 3 | Text-to-SQL analytics | Metric definition, read-only templates, authorized views, query budget, result validation and source display. |
| 4 | CRM-to-service integration | OAuth scopes, adapter contracts, pagination, stable IDs, idempotency, reconciliation, retries, audit. |
| 5 | Streaming chat | SSE, disconnect/cancellation, message IDs, context trimming, partial failure, token limits and observability. |
| 6 | Multi-tenant web SaaS | Tenant identity, DB partition/RLS and cache keys, quotas, backups, request correlation and security tests. |
| 7 | Bulk document ingestion | Durable jobs, content hashes, parser isolation, backpressure, version replacement, failed-record report. |
| 8 | Agent tool platform | Catalog/schema, authorization, execution limits, exact argument approvals, checkpoints, adverse prompt tests. |
| 9 | Local model inference service | Quantization/context limits, queue and concurrency, health, model routing, no cloud fallback, latency/quality benchmark. |
| 10 | Customer profile synchronization | Event ordering, conflicts, deterministic merge policy, transactional outbox, lag alerts and replay. |
| 11 | Notification delivery | Timezones, user opt-in, dedupe, recurring jobs, retry/dead letters, status and user controls. |
| 12 | Real-time dashboard with duplicate timestamps | Aggregation/window, ordered unique time buckets, reconnect replay, snapshot + deltas, monitoring. |
| 13 | Search over product IDs and descriptions | Keyword + semantic search, fusion, filters, availability freshness, exact-ID regression tests. |
| 14 | AI evaluation platform | Labeled test datasets/versioning, correct output/abstention/tool metrics, prompt/model version, trace and regression reports. |
| 15 | Private-network AI deployment | Network allowlists, least privilege, secret manager, data residency, backup/restore, upgrade and rollback runbook. |

## 10 FDE decomposition scenarios
| # | Customer request | Clarifying questions | Pilot |
|---|---|---|---|
| 1 | “Fix our slow support.” | What categories, volume, baseline, knowledge source, approval rules? | Draft replies for one team, compare resolution time and quality. |
| 2 | “Make our onboarding automatic.” | Which tasks are repetitive? Who owns identity and approvals? | Read-only checklist and missing-record detection. |
| 3 | “Find information in contracts.” | Which clauses, access, formats, versions, acceptable review risk? | Cite clauses across an approved small corpus and abstain on blanks. |
| 4 | “Show our monthly performance.” | Definitions, currency, tenant, period, data quality, decision? | Read-only three approved metric templates and charts. |
| 5 | “Assign technicians faster.” | Skills, capacity, geography, SLA, current dispatcher process? | Suggest eligible technicians; human confirms each assignment. |
| 6 | “Connect our CRM and ERP.” | Source of truth, field mapping, rate limits, conflict policy? | One-way sync on synthetic records with reconciliation report. |
| 7 | “Reduce document preparation time.” | Required template, input data, reviewer, sensitive fields? | Draft a fixed form from validated records, reviewer edits. |
| 8 | “Predict inventory shortages.” | Historic demand, lead times, granularity, baseline forecasts? | Baseline rule + retrospective validation, no autonomous purchasing. |
| 9 | “Deploy AI inside our network.” | Hardware, model license, network constraints, data policy, owner? | Local small model + scoped dataset, benchmark quality/latency. |
| 10 | “We need agents everywhere.” | Which workflow really requires dynamic choices? What are risk limits? | Compare deterministic workflow with one bounded read-only agent. |

## Reusable interview rubric (0–5 each)
1. Discovery and requirements: users, data, constraints, metric, scope.
2. Architecture: API contracts, data model, sequence, simple alternative, capacity assumptions.
3. Safety/reliability: permissions, idempotency, recovery, rollback, privacy.
4. Verification: test fixtures, baseline, evaluation, honest metrics.
5. Communication: concrete next step, stakeholder alignment and limitations.

Total /25; use 20+ as a practice target, not a hiring guarantee.
