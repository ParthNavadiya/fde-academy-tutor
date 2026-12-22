# DeployBridge AI — Days 24–28
Customer: a fictional service business synchronizes CRM customers to ticketing system and wants a reviewed integration.
1. Discover current workflow and baseline; define MVP one-direction sync. Draw actors, data flow, acceptance criteria and exclusions.
2. Mock CRM GET customers and ticket API POST customers. Define normalized record, validation, source IDs, pagination, mapping and reconciliation. Persist sync status and idempotency keys.
3. Add AI summarization/draft mapping suggestion only, with explicit approval for change. Build audit log and reject changed proposal. Simulate connection failure and replay.
4. Create Dockerfile and Compose (API + DB), DB volume, health route, test CI pipeline. Design AWS topology and IAM on paper to avoid fees; cloud deployment optional.
5. Record p95 latency, failure counts, queue lag, actual success rate on test data; implement runbook covering timeouts, partial failure and rollback. Pilot initially in shadow mode.
6. Present customer memo: problem, current metric, pilot outcome measured on fixtures, data/privacy boundaries, trade-offs, next iteration. Do not invent real customer ROI.
