# ServicePilot AI — Days 15–21
Customer: a fictional field-service dispatcher. Goal: draft technician assignments, not silently alter operational data.
1. Create SQLite/PostgreSQL fixtures for 10 tickets, staff, skills, availability and policies. Include missing description and no eligible technician.
2. Implement deterministic classification and recommendation baseline, then model-assisted draft. Separate SLA rules from text generation. Tests compare known outcomes.
3. Implement typed state graph: classify → retrieve → recommend → review → execute or reject. Persist run ID, action digest and result; step cap and timeouts.
4. Create a read-only MCP tool get_ticket with tenant enforcement. Use local SDK separately; ensure unknown tools cannot execute.
5. React queue: show recommendation, rationale, evidence, exact proposed change and approve/reject. Approval binds to immutable args; recheck current state and idempotency before mutation.
6. Test duplicate approval, changed args, missing role, stale technician, model outage and downstream failure. Display sample audit events. Measure pilot vs baseline, explain limits and rollout.
