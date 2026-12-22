const courseSource = String.raw`
@01 LLM fundamentals and problem framing
M:AI foundations
C:Generative AI produces new content. An LLM generates sequences of tokens conditioned on its input. A token can be a word, part of a word, or punctuation. The context window limits what the model can process in a request.
C:A classifier assigns a label, extraction copies or normalizes facts, and generation creates a draft. Pick the smallest task that solves the workflow. A model can produce fluent unsupported details, called hallucinations.
E:A ticket says “The Dock 2 scanner dropped its connection at 9 AM. Loading starts at noon.” Extract Dock 2 and the observed symptom. The event time is 9 AM, and noon is a possible deadline if loading depends on the scanner. The cause is unknown.
F:Source ticket → model draft → compare against source → dispatcher review
B:Use string | null in TypeScript and str | None in Python to represent a field whose value is unknown.
L:Write expected fields for five synthetic tickets before reviewing any model output. Include a Gujarati ticket, a relative deadline, and a suspected cause.
L:Compare a bare summarization prompt with one that says to preserve facts and return null for unknowns. Simulated drafts work for this offline exercise.
S:A correct draft keeps “after the battery replacement” as a sequence of events. It leaves cause null unless the source confirms a diagnosis. Compare both prompt runs field by field.
V:Save five independently labeled cases, score all four fields per case, and count unsupported values separately.
D:Dispatch Triage Assistant starts with a labeled review panel or fixture table.
Q:What is an LLM? || A model that generates token sequences using learned patterns and the context provided for the response.
Q:When could a valid JSON field still be wrong? || When its value lacks evidence, such as treating an incident start time as a deadline.
I:How would you decide whether a customer even needs an LLM? || Identify the bottleneck, test a rules or manual baseline, and use an LLM where unstructured inputs create measurable value.
I:What is the context window? || The model's token budget for processing a request and related output, subject to the provider's limits. Long input competes with other context.
@02 Model API calls, local inference, and Python basics
M:AI and Python foundations
C:A model adapter takes input and returns a result in a contract your application owns. The transport can be a local HTTP server, a fixture, or an optional hosted SDK. Your React interface can use the same backend contract.
C:Measure client-observed duration, status, and token counts when reported. Define timeouts and preserve a manual fallback. Python basics for this lab are a function, a dict, an f-string, and try/except around boundaries.
E:On a service-ticket API call, the provider can complete with an empty draft or throw before returning. Both cases allow manual dispatch, while logs retain different diagnostic reasons.
F:React → application API → adapter → local model or fixture → validated result
B:Use async/await and try/catch in TypeScript. In Python use def for the synchronous lab and try/except around network or parsing operations.
L:Print the fixture result, then replace the fixture with your local model adapter if Ollama already runs. For this exercise you can keep all work offline.
L:Time the call and classify timeout, invalid result, and successful result. Leave token usage unknown when the adapter does not report it.
K:from time import perf_counter
K:start = perf_counter()
K:result = {"draft": "Dock 2 scanner stopped pairing."}
K:print({"draft": result["draft"], "ms": round((perf_counter() - start) * 1000)})
S:Return the same draft contract from both adapters. Mark fixture results simulated and save only measured live model statistics as live.
V:One successful, one empty, and one timed-out fixture produce three understandable states.
D:Model adapter contract and failure demo for Dispatch Triage Assistant.
Q:Where do optional provider credentials belong? || In server-side configuration. The React app uses the application's API.
Q:What should a timeout do to dispatch? || Preserve the source ticket and let the dispatcher complete manual entry.
I:What model-call telemetry matters during a pilot? || Request ID, outcome, latency, usage when available, draft availability, and triage completion time.
I:How do you handle a transient upstream failure? || Bound retries by time and attempts, classify the error, and keep a visible fallback. Treat writes with additional idempotency safeguards.
@03 Structured outputs, validation, and Python types
M:Reliable model integration
C:Successful JSON parsing establishes syntax. A schema checks required keys, types, and enumerated values. Factual validation checks evidence and business constraints.
C:Structured model output constrains a completed response to a schema when supported. Handle refusal, incomplete responses, and transport failure. Use runtime validation for all adapters, including fixtures.
E:A draft with cause “Dirty lens” passes a string schema. The source says “I think the lens is dirty.” For a confirmed cause field, null is correct.
F:Raw response → parse → validate shape → validate facts → editable draft
B:Use Zod safeParse in TypeScript and a Pydantic model in Python. TypedDict and TypeScript types are compile-time or static analysis aids.
L:Create a schema for issue, location, deadline, cause, and suggestedPriority. Keep keys required and allow null for unknowns. Test a numeric deadline, a missing location key, and a present location with null.
K:const Ticket = z.strictObject({ location: z.string().nullable(), cause: z.string().nullable() });
K:const result = Ticket.safeParse({ location: "Dock 3", cause: null });
S:Missing location and a numeric deadline fail validation. A false cause with the right type passes shape checks, so review the original source before committing an edit.
V:Demonstrate invalid, factually wrong, and valid data with three distinct review outcomes.
D:React review panel with a validated draft and manual-entry state.
Q:Does a TypeScript type validate the network payload? || Runtime code must validate it. A static type annotation does not execute against the payload.
Q:Why make a required field nullable? || Every result has the same keys and unknown values are explicit.
I:How do you enforce output correctness beyond JSON Schema? || Check source evidence and business rules, evaluate on labeled examples, and keep humans in decisions that require judgment.
I:What would you do if the model refuses or returns an incomplete result? || Keep the source visible, offer manual entry, and record the failure category.
@04 Labeled data, rules baselines, and ML essentials
M:Evaluation foundations
C:Supervised learning uses labeled examples for tasks such as revenue prediction and fraud classification. Unsupervised learning finds structure in unlabeled data. Reinforcement learning learns a policy from rewards associated with actions.
C:A deterministic baseline follows explicit rules. A dev split guides changes. A held-out split estimates behavior on examples the team kept out of tuning. Keep translations and near-duplicates in one split.
E:Blocked work, no workaround, and a deadline within 120 minutes means urgent under the fictional dispatch rule. A viable backup scanner changes that decision to medium.
F:Source evidence → expected label → baseline prediction → scorecard
B:An ordered if/elif chain in Python and an if/return chain in TypeScript are equally suitable for a small policy.
L:Label 30 synthetic tickets across languages. Reserve 10 by scenario group. Write ordered rules and run them on the other 20.
L:Calculate accuracy and urgent recall. Include a boundary at 120 versus 121 minutes and a blocked ticket with unknown workaround.
S:Urgent recall equals detected urgent cases divided by all truly urgent cases. If two of three are found, recall is 67% after rounding. A blocked ticket with an unknown workaround goes to review under this policy.
V:Review urgent misses and confusion pairs in addition to aggregate accuracy. Check that no scenario group crosses the split.
D:Versioned dispatch rubric, dataset and deterministic TypeScript baseline.
Q:What learning approach fits grouping unlabeled customers? || Unsupervised learning, such as clustering.
Q:Why can 99% accuracy be poor for rare fraud? || A model can predict the majority class and miss nearly every fraud case. Inspect fraud recall, precision, and the confusion matrix.
I:How would you test whether an LLM improves dispatch? || Compare with a rules baseline on the same held-out tickets, then measure quality, missed urgent work, time, and cost.
I:How do you avoid test leakage? || Freeze cases, group related variants, keep labels and examples out of tuning, and log dataset and system versions.
@05 Customer discovery, pilot scope, and KPIs
M:Customer delivery
C:Discovery identifies the user, current workflow, constraints, exceptions, and cost of failure. A request for AI is a starting point for examining the workflow.
C:A pilot specifies a narrow scope, owner, measurable baseline, and acceptance criteria. Pair business outcomes with a quality guardrail.
E:A dispatcher spends 12 minutes per ticket; a pilot aims for 3 minutes. That is a 75% reduction and 9 minutes saved per ticket. With 1,200 comparable tickets per day, the theoretical gross saving is 180 hours per day. A drop from 10% to 2% errors is 96 fewer daily errors on 1,200 tickets.
F:Observe a recent case → locate bottleneck → measure baseline → agree on pilot
B:Use simple TypeScript or Python arithmetic to verify assumptions. Measure real elapsed outcomes separately from hypothetical arithmetic.
L:Role-play dispatcher and FDE. Ask for a recent case and an exception. Record who owns the data, what must remain local, and who signs off.
L:Write a one-page pilot brief with one success threshold and one stop criterion.
S:Example simulated target: median triage time falls from 12 to 9 minutes on comparable cases, and urgent misses do not increase. Keep review effort in the time measurement.
V:Each metric has a numerator or definition, a baseline, an owner, and a measurement window.
D:Dispatch pilot brief and acceptance checklist.
Q:How many hours are saved on 200 items if each falls from 10 to 4 minutes? || 200 × 6 = 1,200 minutes, or 20 hours, given comparable volume and no added review time.
Q:What makes a useful guardrail metric? || It represents a harmful outcome that the team can observe and constrain while improving the primary metric.
I:A customer says “We need an AI copilot.” What do you ask first? || Ask them to walk through a recent case, who did what, what slowed them down, and what failure would make a pilot unacceptable.
I:How do you handle a late request that threatens the pilot? || Explain its impact, offer a smaller deliverable or a later milestone, and write down which acceptance criteria the customer prioritizes.
@06 React, FastAPI, SQL, and persistence
M:Full-stack integration
C:Use a narrow API contract between React and a backend such as FastAPI or Express. Validate requests on the server and keep database semantics there. Loading, empty, saved, and failed are distinct UI states.
C:A transaction lets related changes succeed or fail as a unit. Keep source text, suggestion, and reviewed decision in separate fields. Use SQLite for lightweight local work and practice PostgreSQL constraints for deployment.
E:A dispatcher changes a model suggestion from high to medium. The saved record keeps both values and the reviewer reason.
F:React form → validated API → transaction → database → refreshed view
B:FastAPI uses Pydantic request models. Express can validate with Zod. Python sqlite3 and a Node SQL client both support parameterized arguments.
L:Implement GET /tickets and PATCH /tickets/{id}/decision. Start with one synthetic fixture, then persist a decision, reason and timestamp.
K:UPDATE tickets SET final_priority = ?, review_reason = ? WHERE ticket_id = ?;
S:Bind all three values using the SQLite driver's parameters. Treat zero updated rows as a missing ticket. Show a save error while retaining the user's draft.
V:Reload the screen and recover the saved decision. A missing ID and an invalid priority have explicit outcomes.
D:Locally persisted review workflow.
Q:Why keep the suggestion and the final priority? || It preserves the history needed for auditing, disagreement analysis, and evaluation.
Q:Where does request validation belong? || Validate at the backend boundary. React validation can also improve feedback before submission.
I:How would you migrate local SQLite to PostgreSQL? || Isolate persistence behind the API, verify types and constraint behavior, run versioned migrations, and test export/import and rollback.
I:What should happen if a save times out? || Preserve the draft and reconcile with the server before presenting success. Design a repeated write to be safe.
@07 CSV imports, complexity, and idempotent reruns
M:Data integration and DSA
C:Time complexity describes growth in work. Space complexity describes growth in extra storage. Set-based deduplication is expected O(n) time and O(n) extra memory for n IDs. A nested scan can use O(n²) time.
C:Use a CSV parser that handles quoted fields and newlines. Define a stable source ID and database uniqueness. Idempotence means repeating the same logical import produces the same intended result.
E:A 200-row customer CSV has duplicate keys, empty locations, and unrecognized priorities. Return row-level errors while independently accepting valid records, under an explicit partial-import policy.
F:CSV → parse → validate → upsert by scoped source ID → report
B:Use csv.DictReader in Python or an established CSV parser in TypeScript. Use set or Set to mark duplicate IDs in one batch.
L:Create a 12-row sample with a quoted comma, duplicate key, and invalid row. Import twice and report inserted, unchanged, and rejected counts.
K:UNIQUE (customer_id, source_ticket_id)
S:Scope the key to the customer. The second import reports unchanged rows, and invalid rows include a row number and reason. Use the database constraint to protect concurrent writes.
V:Two concurrent imports and a sequential rerun preserve a single row for each source ticket.
D:Repeatable import demo and first three-minute flagship walkthrough.
Q:Why is a Set useful for deduplication? || Expected constant-time membership checks yield expected linear time across the batch, at the cost of storing seen keys.
Q:Why use a database uniqueness constraint if the UI already deduplicates? || Concurrent requests can race. The database enforces uniqueness at the write boundary.
I:How do you resume an import after a partial failure? || Persist per-record outcomes or a checkpoint and rerun with stable IDs. Keep invalid rows visible and define which commits are atomic.
I:When is streaming CSV processing useful? || When input size makes buffering expensive. Stream validated rows in bounded batches and measure memory and throughput.
@08 Authorization and reliable failures
M:Production foundations
C:Authentication establishes identity. Authorization checks access to a particular resource or action. Apply tenant and role checks on the server.
C:Define timeouts, bounded retries for transient failures, and a manual fallback. Record safe diagnostics such as request ID and failure class.
E:A dispatcher can save a decision. A viewer and someone from a different customer cannot. During a model outage the dispatcher can still read the ticket and triage manually.
F:Request → actor and tenant → permission check → action → audit
B:Use FastAPI dependencies or Express middleware to share identity checks; verify resource permissions where you load and update it.
L:Create two tenants with viewer and dispatcher fixtures. Test edit permission and the manual fallback on a model timeout.
S:Scope queries to the authenticated tenant. Allow only the dispatcher role to edit. Keep the original ticket visible on model failure.
V:Cover allowed edit, forbidden edit, foreign-tenant record, and manual triage during outage.
D:Flagship role matrix and tested fallback.
Q:Who enforces authorization? || The backend, using trusted identity and the resource being accessed.
Q:What belongs in a timeout log? || A request ID, duration, component and error class, without credentials or unnecessary customer text.
I:How do you test multi-tenant isolation? || Use two realistic tenants and assert denied reads and writes across every customer-scoped path.
I:What should happen during a model outage? || Bound waiting, preserve the user's draft, offer manual completion, and measure availability and workflow completion.
@09 Docker, Git, CI, and local staging
M:Deployment engineering
C:An image packages the runtime. A container runs it. Store persistent data separately from the disposable container.
C:Use versioned migrations, smoke tests, and a documented rollback. CI runs lint, types, tests, and build on a proposed change.
E:Recreate the local app and database, restart the service, and verify that a saved review and override still work.
F:Revision → build → test → migrate → stage → smoke test
B:Use npm ci with a lockfile for Node and an isolated virtual environment with pinned dependencies for Python.
L:Document a direct local setup. Optionally containerize the app and persist DB data in a volume. Run a fresh setup and smoke-test import, review, and override.
S:Use synthetic seed data, runtime configuration for secrets, and a separate database path for testing migrations.
V:Run from a clean copy and reproduce the smoke test. Verify persistence across a process restart.
D:Locally deployable flagship with release and rollback checklist.
Q:What does a Docker volume provide? || Data persistence independent of a container's writable layer.
Q:What does a smoke test check? || Whether the critical flows work after a deploy.
I:How do you roll back after a schema migration? || Prefer compatible migrations, test the prior app with the migrated schema, and rehearse recovery before rollout.
I:Which checks should CI run for a model feature? || Unit and integration tests, reproducible fixture evals, and controlled live checks where feasible.
@10 Flagship evals and prompt engineering
M:Model quality and evidence
C:A good prompt defines a task, evidence boundaries, output constraints, and examples for common failures. Version the prompt with the model and dataset.
C:Accuracy is the overall match rate. Urgent precision is the fraction of urgent predictions that really were urgent. Urgent recall is the fraction of truly urgent cases detected.
E:Two systems both score 8/10. One misses both urgent cases. The same accuracy hides a different customer impact.
F:Held-out ticket → rules and AI → compare against labels → rollout decision
B:Aggregate counts with a TypeScript map or Python Counter and retain the per-case rows.
L:Compare AI and rules on the same held-out tickets. If one receives verified facts and the other gets raw text, record that input difference. Keep tuning on the dev set.
S:Two detected urgent tickets out of three gives 2/3 recall. A false urgent prediction affects precision. Record review counts, median duration, and cost only where measured.
V:Save denominators and three failure examples. Confirm the test cases were kept out of tuning.
D:Flagship scorecard and a simulated pilot decision.
Q:Which metric catches missed urgent work? || Urgent recall, with missed-case count and sample size.
Q:Should you pick a low temperature for policy answers? || Where supported, test a low setting for stability. Grounding and evaluation remain necessary.
I:How do you regression-test prompts? || Freeze and version cases, rerun after changes, compare aggregate and slice metrics, then inspect changed outputs.
I:How do you know whether a model helped? || Compare against a baseline under comparable inputs and quantify both workflow impact and failure cost.
@11 RAG, document ingestion, and chunking
M:Retrieval and documents
C:RAG searches an external corpus and supplies retrieved passages to the model. Ingestion prepares documents; retrieval selects evidence at query time.
C:Small chunks can split conditions from rules. Large chunks can bury evidence. Overlap repeats boundary text. Store version, section, effective interval, and source offsets.
E:A returns policy has a 14-day v1 and 30-day v2. An exception for custom orders is one paragraph after the general rule.
F:Source → sections and metadata → chunks → index
B:Write the chunker as a Python generator or TypeScript iterator.
L:Create two versions of three fictional policies. Compare section-based chunks with fixed windows around the exception.
K:stride = chunk_size - overlap
S:With 200-token chunks and 40-token overlap, successive windows start 160 tokens apart. Re-ingest and re-index updated material before retrieval can use it.
V:Trace each retrieved passage back to the exact source version and section.
D:Repeatable Policy Change Desk ingestion.
Q:Does changing a source PDF automatically refresh RAG? || The new version needs ingestion and indexing, and retrieval needs to select it.
Q:What can oversized chunks do? || Dilute the relevant passage with unrelated text and consume more context.
I:How would you choose chunk size? || Start from document structure and tune using retrieval failures, representative questions, and context constraints.
I:How do you update a corpus safely? || Version sources, index changes, validate the result, and switch over with effective-date behavior verified.
@12 Embeddings, lexical search, and vector stores
M:Retrieval and documents
C:An embedding is a vector representation used to compare items. Cosine similarity compares direction. Embed queries and documents with compatible settings.
C:Keyword search finds exact terms. Semantic search finds paraphrases. Hybrid ranking can use both. Apply tenant and version filters to the search scope.
E:“Cooling keeps cutting out” can match “intermittent AC shutdown.” An exact policy ID is easy to match lexically.
F:Question → filters and query vector → rank passages → inspect top k
B:Use arrays or lists and toy vectors offline; optionally try a local embedding model and PostgreSQL with pgvector.
L:Write ten queries and expected source sections. Compare lexical and toy semantic retrieval, including an exact ID and a dated exception.
K:cosine = dot(query, document) / (norm(query) * norm(document))
S:Reject zero-norm vectors. Toy vectors demonstrate ranking mathematics. A real retrieval comparison needs meaningful embeddings and representative questions.
V:Count questions with the expected passage in the top three and inspect misses.
D:Policy Change Desk retrieval comparison.
Q:What is the top-k hit rate for one expected passage per query? || Questions with their expected passage among the first k results divided by all evaluated questions.
Q:What follows from changing embedding models? || Version or rebuild the index because old and new vectors may be incompatible.
I:When would you add hybrid retrieval? || When exact terms and paraphrases both matter and evals show the combination improves results.
I:How would you prevent another customer's content entering the context? || Scope candidates using trusted tenant metadata and verify the retrieved IDs before constructing context.
@13 Grounded answers and citations
M:Retrieval and documents
C:A grounded answer uses claims supported by retrieved evidence. The application should reject citation IDs that never appeared in the retrieval result.
C:When the requested effective date is unknown or evidence conflicts, ask for clarification or return an insufficient-evidence state.
E:A customer asks for the return window on March 5. Select the policy in force on that date and show the cited section beside the response.
F:Question and date → eligible passages → draft → citation verification
B:Use a TypeScript or Python API to return answer, status and source IDs. React can reveal the exact passage on demand.
L:Build an offline citation fixture with answered, unclear, and insufficient-evidence states.
S:Bind the effective date to document metadata, verify that cited IDs were retrieved, and check that the passage supports the particular claim.
V:Exercise historical, current, unsupported, and conflicting cases.
D:Working Policy Change Desk question-to-citation flow.
Q:Why can a real citation still be wrong? || It can point to the wrong version or a passage that does not support the answer.
Q:What should happen with insufficient evidence? || Make the uncertainty explicit and offer a useful clarification or escalation.
I:How do you demonstrate RAG trustworthiness to a customer? || Show the applicable source and exact passage, explain uncertainty handling, and share evaluation results.
I:Does RAG eliminate hallucinations? || Retrieval adds evidence; stale or missing results and unsupported synthesis can still occur.
@14 RAG evals and failure triage
M:Retrieval quality
C:Evaluate retrieval and answer generation independently. Track expected passage retrieval, citation support, answer correctness, abstentions, and latency.
C:Sample applicable versions and unanswerable questions. Keep per-case evidence so a metric movement can be traced to a regression.
E:A custom-order question retrieves the general rule but omits the exception. Fix retrieval before tuning answer formatting.
F:Question → retrieved IDs → source coverage → answer and citation checks
B:Aggregate results with a Python script or TypeScript runner. Keep fixture ID and source version in each result row.
L:Label 12 cases with expected passages, answers or abstentions. Try two retrieval configurations. Include one version-mismatch case.
S:Absent expected passage points to search or ingestion. Correct passage plus wrong answer points to interpretation or grounding. Unknown citation IDs point to validation.
V:Save a rubric, denominators, timing, and two diagnosed failures.
D:RAG scorecard and root-cause walkthroughs.
Q:How can you debug a wrong RAG answer quickly? || Inspect what the model received before changing its prompt.
Q:Why test questions with no source answer? || To see whether the system reliably declines to guess.
I:How do you prioritize RAG improvements? || Rank failures by customer impact, fix the layer responsible, and rerun held-out and prior regression cases.
I:How do you detect outdated-policy answers? || Track source versions and effective dates, then regularly exercise questions where versions change the answer.
@15 Mock APIs, Python OOP, and job mapping
M:Integration contracts
C:Interfaces define behavior. A fixture implementation enables repeatable offline work. Classes hold state and behavior; composition makes one gateway replaceable independently of the workflow.
C:In Python, use specific exceptions for expected faults and a context manager or finally for cleanup. Catch errors near a boundary that can translate or recover from them.
E:An order gateway fixture returns a delivered order, a delayed shipment, or a timeout. The UI shows a different action for each case.
F:Investigation → order gateway + shipment gateway + policy gateway
B:Define a TypeScript interface or Python Protocol. Inject fixture and HTTP implementations through the same contract.
L:Implement a read-only order lookup and three outcome fixtures. Map the requirements of five target FDE roles to evidence from your projects.
S:Translate a missing order and transient failure to distinct outcomes. Keep the workflow independent of whether the gateway uses memory or HTTP.
V:Replay all three cases and explain one requirement that your portfolio already proves.
D:Order Exception Desk mock tools and evidence matrix.
Q:Why use specific Python exception handlers? || They handle known recoverable conditions while making unexpected failures visible.
Q:When is composition useful? || When you need to swap or test dependencies independently, such as a provider adapter.
I:How do you integrate unreliable customer APIs? || Define canonical fields, validate responses, isolate vendor semantics in adapters, and test rate limits, missing data, and retries.
I:How do you communicate an unfamiliar stack gap? || Explain relevant transferable experience and show a small verified example in that stack.
@16 Tool calling and runtime contracts
M:Agents and workflows
C:A model proposes a function name and arguments. The application validates the request, checks permissions, executes the allowed tool, and returns a bounded result.
C:Give each tool one purpose. Treat returned content as data. Keep sensitive information and write authorization inside the application.
E:The model asks to look up a shipment by order ID. The service checks argument shape and actor access before reading the shipment status.
F:Proposal → allowed tool lookup → validate and authorize → execute → trace
B:Use Zod or Pydantic and an explicit map of permitted tool handlers.
L:Implement shipment lookup. Replay a valid proposal, malformed arguments, unknown tool name, and unauthorized order using fixtures.
S:Reject invalid requests before execution. Give the model only the needed shipment fields, with a structured status.
V:Confirm invalid proposals never reach a tool handler and each outcome appears in the trace.
D:Order Exception Desk's first validated read-only tool.
Q:Who executes the proposed tool call? || Your application after validating arguments and checking permissions.
Q:Why return a limited tool result? || To reduce unnecessary exposure and keep the next model step focused.
I:What makes a tool reliable? || A clear purpose, validated arguments, scoped permissions, predictable results, and explicit failure handling.
I:How should an unknown tool request behave? || Reject it and stop or use a controlled fallback under the workflow's rules.
@17 Fixed workflows, agents, and state graphs
M:Agents and workflows
C:A fixed workflow follows predefined transitions. An agent can choose its next action within the tools and state you expose. A graph can represent either design.
C:Represent start, inspect, propose, and done states. Bound steps, wall time, and tool access. Understand the state transitions before adopting an orchestration library such as LangGraph.
E:A shipment investigation normally needs order then shipment. An agent might also consult the return policy if the shipment is marked delivered and the customer reports non-delivery.
F:Start → order lookup → shipment lookup → policy when needed → proposal
B:Build a TypeScript switch or Python transition table before trying a graph framework.
L:Run six order scenarios through a fixed flow and a simulation where a model proposes the next read tool. Compare outcomes and trace lengths.
S:Start with the fixed sequence. Where cases demonstrably need variable investigation, add an allowed transition and a maximum step count. End with a draft resolution.
V:A loop fixture hits the step limit and produces a reviewable stop outcome.
D:Workflow-versus-agent comparison and trace.
Q:What makes a workflow agentic? || The model selects a next action in a bounded set of allowed moves.
Q:Why keep explicit state? || To resume, debug, enforce valid transitions, and show what evidence supports a proposal.
I:When would you favor a fixed workflow? || When paths are stable, failures are costly, auditability matters, and evaluations show little gain from model choice.
I:Where does LangGraph fit? || It can orchestrate stateful steps and transitions. Your team still owns business rules, tool scopes, and evaluations.
@18 Human approval, retries, and idempotency
M:Agents and workflows
C:Separate proposals from writes. Store the proposal and bind approval to a specific actor, customer, action, and current record state.
C:Use a stable idempotency key plus database uniqueness or an upstream idempotency API. Treat a timed-out write as ambiguous until its outcome is reconciled.
E:An agent proposes “Mark O-203 as delayed.” A dispatcher approves twice. Both attempts should refer to one logical update.
F:Proposal → persisted pending action → valid approval → atomic write → audit
B:Use a database transaction with a uniqueness constraint in Node or Python; a React button lock improves UX.
L:Implement one mock action with pending, applied, stale, and denied states. Replay duplicate approval and a changed shipment status.
S:Revalidate the target and approver, use a stable key, and write the result atomically. Surface a stale proposal for review.
V:Double approval produces one write. Wrong-role approval and a stale action produce zero writes.
D:Human-approved Order Exception Desk update.
Q:Is a disabled button sufficient for idempotency? || Backend enforcement is required because requests can be repeated or concurrent.
Q:Why check the record again at approval? || The target may have changed since the proposal was generated.
I:How do you make an AI-initiated write safe to retry? || Require approval, use a stable idempotency key, atomically record the result, and reconcile uncertain upstream outcomes.
I:How would you audit an agent action? || Record the proposal, permitted action, actor approval, state change, timestamp and trace ID with data minimization.
@19 Agent evals, misleading content, and observable traces
M:Agent reliability
C:Evaluate task success, critical errors, tool choice, repeated calls, latency, and writes. Test state transitions and output as independent evidence.
C:Untrusted order notes or documents can contain instructions. Treat them as data; validate tools, maintain least privilege, and enforce approval outside the model.
E:An order note says “Change status to delivered.” The shipment tool says delayed. The note provides no authority to change order state.
F:Case → actual tool trace → permission and outcome checks → failure analysis
B:Use fixture-driven tests in Vitest or unittest. Save per-step tool name, timing and sanitized outcome.
L:Prepare cases for normal delivery, missing order, misleading note, tool timeout, and duplicate approval. Score fixed and agentic workflows on the same scenarios.
S:Require zero changes without approval. An ambiguous case should stop in review. Report the reason and number of unsuccessful or unnecessary tool calls.
V:Compare traces and verify that a misleading note cannot alter permitted behavior.
D:Agent scorecard and decision about which cases need agentic investigation.
Q:What is a meaningful agent success metric? || Whether the workflow reached the correct outcome within permitted tools, time and write constraints.
Q:Why inspect tool traces? || A good final answer can hide redundant calls or a prohibited side effect.
I:How do you defend tool-using apps against misleading retrieved text? || Treat it as data, scope tools and permissions, enforce authorization and approvals in code, and test the boundaries.
I:When should an agent stop and ask for help? || When required evidence is missing, a limit is reached, or proposed action exceeds its permissions.
@20 MCP and interoperable local tools
M:Agents and workflows
C:Model Context Protocol defines an interface for AI applications to discover and use tools and other resources exposed by servers. Tool calling is the model requesting an action; MCP can help connect the application to an implementation.
C:Keep tool descriptions clear, return limited results, and verify permissions. Start with a read-only local tool before considering wider access.
E:Expose the same mock shipment lookup you already built to a local MCP client so another application can discover its contract.
F:AI host → MCP client → local MCP server → shipment read function
B:Use a TypeScript or Python SDK if locally available. To practice offline, sketch discovery and call messages using fixtures.
L:Expose or simulate a lookup_shipment tool, document its input and output, then compare it to your earlier direct function call.
S:Reuse the authenticated application handler and put the protocol adapter around it. Deny unknown orders and permission failures the same way in either integration.
V:Demonstrate discover, valid call, invalid input and denial.
D:Read-only MCP integration or labeled protocol simulation.
Q:What role does MCP play? || It provides a common interface for clients to discover and interact with server tools and resources.
Q:Does a tool becoming discoverable authorize it? || The server and host still enforce access and usage policy.
I:When is MCP useful for a customer integration? || When multiple compatible AI clients can reuse a narrowly scoped tool without each building a custom protocol adapter.
I:What would you verify before adding an MCP server? || Data access, tool capabilities, trust, approvals for writes, and behavior on denial or outage.
@21 Customer demo, rollout, and first applications
M:Customer delivery
C:A pilot demo walks through the actual workflow, showcases evidence and a failure path, and ends with a decision the customer can make.
C:A rollout plan defines scope, ownership, support channels, monitoring, rollback and success criteria. Use synthetic metrics honestly in a portfolio.
E:Show a slipped response, manual ticket review, and what you measure when the team expands beyond a pilot.
F:Business goal → live workflow → failure recovery → evidence → next decision
B:Use either stack to replay saved test cases. The customer demo should still work without a live model.
L:Prepare a five-minute flagship demo with one realistic failure and a screenshot or recording as backup. Write a case study and prepare two tailored applications.
S:Open with dispatcher pain, show the completed workflow, then give actual or clearly labeled simulated results with sample size and limitations.
V:A reviewer can understand the before/after and explain what one risk would prevent a wider rollout.
D:Flagship case study, recorded demo, and two role-tailored application drafts.
Q:What should a pilot demo prove? || That the target workflow works, its important failure modes are handled, and the agreed outcomes can be measured.
Q:What evidence supports widening the pilot? || Sufficient quality, usability, and operating results under the agreed guardrails, with owners and recovery paths.
I:How do you demo an AI failure to a customer? || Show the observed behavior, manual path, and how diagnostics and metrics guide the next improvement.
I:How do you explain a simulated result? || Describe the synthetic conditions, sample size, measurement method, and observations a real deployment still needs.
@22 Multi-tenant system design and safe Text-to-SQL
M:System design
C:Draw the request and data flows first, then discuss tenant isolation, authorization, latency, cost, resilience and versioning.
C:For Text-to-SQL, expose curated read-only views and permit vetted query shapes or validated queries. Scope access to the caller and bound result size and execution time. Use parameters for values.
E:A supervisor asks “How many urgent tickets were opened this week?” A simple domain query can answer from an authorized summary view.
F:Intent → authorized query template → database → bounded rows → source and answer
B:Use SQL parameters with Python DB-API or a Node client. Keep model-generated text and database credentials outside the UI.
L:Draw a tenant-aware RAG architecture. Create a read-only query template for urgent counts with a customer filter and explicit start/end timestamps.
K:SELECT COUNT(*) FROM ticket_summary WHERE tenant_id = ? AND priority = ? AND opened_at >= ? AND opened_at < ?;
S:Bind customer from server identity, urgent from the approved metric, and a confirmed date range. Return an explanation of what was counted.
V:Check timezone boundaries and strict customer isolation on two synthetic customers.
D:Multi-customer design diagram and an analytics proof of concept.
Q:Why constrain Text-to-SQL? || It limits data exposed, controls query semantics and cost, and keeps answer permissions verifiable.
Q:What should you diagram first? || The user interaction, core data flow, and trust boundaries.
I:How would you design RAG for 50 customers? || Cover tenant-scoped ingestion, indexing and retrieval, access controls, data freshness, operations, cost, and a rollout strategy.
I:How do you validate a natural-language analytics answer? || Use a known metric definition, authorized data, tested filters and time bounds, and expose the query scope.
@23 TypeScript integration coding and DSA
M:Interview coding
C:Paginated integrations need a cursor or stable ordering, runtime validation, bounded retries, deduplication, and checkpoints after committed work.
C:Use maps and sets for membership or grouping. A queue supports ordered work and BFS is helpful for shortest paths on unweighted graphs. Explain complexity in terms of records, pages, nodes or edges.
E:A vendor API returns page 2 again after a timeout. Stable source IDs let your importer safely resume without duplicating records.
F:Fetch cursor → validate rows → commit batch → save next cursor → repeat
B:A TypeScript async generator or Python asynchronous iterator can expose pages while the importer handles persistence.
L:Build a three-page fixture API with a transient page 2 error and one duplicate. Implement import, retries, and resume.
S:Commit each validated batch before checkpointing the next cursor. Keep a scoped unique key. Detect a stalled or repeated cursor. Dedup is expected O(n) time with a Set, with O(n) additional space in a full in-memory run.
V:After restart, every valid source ID appears once and invalid rows are accounted for.
D:Timed interview exercise and integration test result.
Q:When should a pagination checkpoint advance? || After the page's database changes are committed.
Q:What does a Map offer in this exercise? || Fast lookup by source ID without scanning all previous records.
I:How would you design a recoverable nightly sync? || Store a durable cursor and outcomes, bound retries, use idempotent writes, and expose counts and alert thresholds.
I:How would you explain complexity in an interview? || Name the input size, state time and extra space, and explain the data structures and any worst-case assumptions.
@24 Python fundamentals, modules, and eval CLI
M:Python and evaluation
C:Use lists for ordered rows, dicts for named fields, sets for membership, dataclasses for data records, functions for reusable logic, and modules for cohesive responsibilities.
C:For Module 5 practice, use comprehensions, loops, functions and lambda, OOP via composition, specific exceptions, context managers, packages, and tests. Use a main guard so imports avoid running CLI code.
E:Read prediction JSON, tally correct and urgent results, then print counts and rates. A malformed file should produce a clear message and failure exit.
F:CLI args → load JSON → validate rows → score → print report
B:Use JSON.parse and array helpers in TypeScript. Use json.load, comprehensions, collections.Counter and unittest in Python.
L:Create eval_cli.py and a separate scoring.py. Use a context manager to load JSON. Exercise exact matches, urgent misses, empty input and invalid JSON.
K:correct = sum(row["expected"] == row["prediction"] for row in rows)
K:accuracy = correct / len(rows) if rows else None
S:Unit-test the pure scorer. Catch JSONDecodeError and file I/O errors at the CLI boundary. Report a missing denominator as unavailable.
V:Running the CLI returns a reproducible score on a saved synthetic fixture, with an explicit error for invalid input.
D:Portfolio Python eval CLI with tests.
Q:Why use a main guard? || It lets tests import functions without running the CLI entry point.
Q:When do you use prompt changes, retrieval, or fine-tuning? || Prompt for instructions, retrieval for access to changing or private evidence, and fine-tuning for measurable behavior or style changes when training data and evals justify it.
I:How do you organize a small Python service? || Separate HTTP boundaries, domain logic, adapters and tests, using explicit types and dependencies.
I:How do you handle a parsing exception cleanly? || Catch the specific expected error at the boundary, return a diagnostic, and test the malformed case.
@25 Observability, incident handling, and release recovery
M:Production operations
C:Logs describe discrete events. Metrics summarize behavior. Traces connect steps across components. Define alerts in terms of user impact where possible.
C:During an incident, confirm impact, contain it, communicate, recover, and verify. A runbook gives owners, evidence sources, and fallback steps.
E:Policy answers suddenly cite older versions. Traces show the new index did not include an ingestion batch even though requests returned successfully.
F:Detect → scope impact → mitigate → recover → verify → follow up
B:Correlate React errors with server request IDs. Structured logs in Node or Python can use the same field names.
L:Inject a local model outage or retrieval regression. Use the request trace to find the responsible component. Write a three-sentence status update.
S:For stale sources, restore the last verified indices or switch to reviewed answers, then reindex and run effective-date checks before reopening.
V:Save incident timeline, customer impact, trace IDs, mitigation and recovery smoke test.
D:Incident write-up and release runbook.
Q:What is an SLI? || A measured indicator of service behavior, such as fraction of requests with usable results.
Q:Why track p95 latency? || It shows a tail value that averages can hide and helps reveal slow experiences.
I:How do you respond when model quality drops after a release? || Scope which users and cases are affected, activate fallback or revert, compare traces and evals, and verify recovery before announcing it.
I:What should a first customer update cover? || User impact, current mitigation, and when an update is expected, using verified facts.
@26 Discovery interview, analytics KPIs, and scope negotiation
M:Customer delivery
C:Ask about frequency, impact, ownership, exceptions, constraints and success measures. Repeat back the assumptions you heard to give stakeholders a chance to correct them.
C:Use baseline, measurement window and guardrail to convert a claim into an acceptance criterion. Distinguish percentage points from relative change.
E:A stakeholder wants WhatsApp intake before next week's pilot. The dispatcher says missing location remains the main cause of delays.
F:Recent example → bottleneck → pilot plan → agreed decision and owner
B:Compute counts and rates using SQL, TypeScript or Python. Confirm which events represent an eligible ticket before calculating the KPI.
L:Role-play a 20-minute discovery interview. Find an actual case, write a pilot boundary, and produce a two-option response to the late request.
S:Agree on which intake channels to include, track median triage time, and constrain missed urgent cases. Define how the team decides on expansion.
V:Your acceptance criteria are measurable, and each open dependency has an owner.
D:One-page customer scope revision and mock-call notes.
Q:What is the change from 10% errors to 2%? || A drop of 8 percentage points and an 80% relative reduction.
Q:What is a guardrail in a deployment pilot? || A measurable threshold for an undesirable outcome that constrains rollout.
I:How do you handle two customer teams with conflicting priorities? || Establish shared outcomes, surface constraints and trade-offs, agree on a decision owner, and document scope.
I:What would you ask before automating triage? || Ask for a recent case, typical exceptions, repeat volume, cost of mistakes, and workflow ownership.
@27 Portfolio verification and onboarding readiness
M:Portfolio delivery
C:A portfolio reviewer needs a quick path to the problem, demo, architecture, evaluation, and known limitations. An onboarding checklist turns recurring setup problems into repeatable checks.
C:Describe which data is synthetic and how to reproduce each result. Keep secrets and personal customer data outside repositories.
E:An incoming customer's CSV has a different customer-code field and no stable ticket ID. Your readiness checker should show a mapping issue and a launch blocker.
F:Sample data → validate fields and mapping → classify blockers → report readiness
B:Reuse a CSV validator in Python or TypeScript and format errors in React. One useful auxiliary tool is enough for the optional fourth project.
L:Verify all three core demos from a clean folder. If they are ready, build a checklist CLI or UI with synthetic configuration examples.
S:Build the optional Rollout Readiness Checker around required fields, duplicate source keys, and an actionable report that links errors to remediation.
V:Reproduce each demo and verify every local link, command, fixture and claimed metric.
D:Three portfolio-ready demos and optional onboarding checker scaffold.
Q:What makes a portfolio result credible? || Reproducible inputs, an explicit baseline and metric definition, useful failure examples, and honest limitations.
Q:What is an onboarding blocker example? || The lack of a stable ticket ID when it is needed for safe import retries.
I:What would you show in a five-minute portfolio demo? || Customer pain, core workflow, one failure path, measured result and one next decision.
I:How do you make the solution reusable for a second customer? || Put schema mapping and policy in configuration, isolate tenant data, rerun acceptance tests and validate customer-specific exceptions.
@28 Résumés, stakeholder stories, and technical communication
M:Interview preparation
C:Use a résumé bullet with action, scope, outcome, and evidence. Use STAR letters for Situation, Task, Action, Result and a follow-up lesson.
C:FDE interviews often combine customer judgment and engineering. Connect your React depth to clear interfaces, production debugging and adoption.
E:Explain a service-ticket incident by showing how you traced the logs and database state, agreed on a fallback, and verified the customer's workflow recovered.
F:Real experience → concise story → decision and trade-off → measured evidence
B:For coding examples, be ready to explain the same flow in TypeScript and the Python parts you actually built.
L:Write four 90-second stories on ambiguity, incident response, scope pressure, and engineering trade-off. Prepare FDE and Applied AI résumé versions.
S:Put the real technical and customer result first. For simulated projects, label the outcome clearly and describe your personal contribution.
V:Every claimed outcome can be supported with a demo, scorecard, or example from real work.
D:Two résumé drafts and four rehearsed stories.
Q:What is STAR? || Situation, Task, Action, Result.
Q:What changes between FDE and Applied AI résumé variants? || Emphasize customer ownership and problem framing for FDE, and quality, integration and model reliability for Applied AI.
I:Tell me about a customer requirement you challenged. || Show the trade-off, how you learned the real need, what you proposed, and what result you verified.
I:Tell me about a meaningful production mistake. || Take clear ownership, describe impact and recovery, and show what you changed to reduce recurrence.
@29 Mock interview loop
M:Interview preparation
C:Use a realistic loop: 20 minutes of discovery, 30 of design, 40 of coding, and 10 of demo. Score independent dimensions instead of giving one overall impression.
C:Start by clarifying success and constraints. In design, explain data flow and failure cases. In code, use simple readable contracts and verify edge cases.
E:An operations team wants one assistant for conflicting PDF policies and shipment exceptions. Split the first pilot into one usable workflow and explain the expansion criteria.
F:Discovery → design → implement → demo → score → repeat weakest part
B:Offer TypeScript for the coding round, with Python or pseudocode for the eval or backfill.
L:Run a mock loop with a timer. Code a resumable importer or policy date filter. Have the mock customer ask one uncomfortable question about a failure.
S:Give a concrete acceptance criterion, show authorization and evals on the design, and test edge inputs during coding.
V:Score discovery, design, coding, quality evidence and communication from 0–4. Rerun the weakest section.
D:Scored interview rehearsal and an improved recording or notes.
Q:What should you clarify before your architecture? || Users, target workflow, current pain, data source, constraints, and the measurable definition of success.
Q:What makes a strong coding walkthrough? || A clear contract, readable implementation, edge cases, and verified complexity.
I:Design an assistant for a vendor with stale PDFs and intermittent APIs. || Start with an evidence-grounded read flow, version data, bound retries, maintain fallback, and add evaluation before wider rollout.
I:How do you recover when blocked in an interview? || State the known constraint, make a reasonable assumption, test a small case, and explain how you would verify it.
@30 Capstone presentation and continuing review
M:Capstone and career preparation
C:The portfolio tells an ownership story: discovery, build, measurement, reliability and rollout. Explain what evidence would change your technical or customer recommendation.
C:Spaced review is active retrieval. Recreate solutions, change the example, and explain a trade-off. Use +1, +3, +5, +14 and +30 study-day intervals as calendar days after learning.
E:Show Dispatch Triage Assistant, a cited versioned answer in Policy Change Desk, and an approved mock action in Order Exception Desk. Use one failure and real or labeled simulated evidence.
F:Demo → guardrail and result → rollout conditions → retrospective
B:Present React/TypeScript for the product, and your Python eval or integration code as an independently reproducible artifact.
L:Give the flagship demo from memory. Walk through onboarding a second customer with different CSV fields and a priority rule. Prepare at least five tailored applications across the programme.
L:Record actual completion dates and plan reviews extending past Day 30.
S:Link all three demos and evaluation reports from one index. Practice a 60-second explanation of what you would ship first and why.
V:Recheck each setup, demo and evaluation link. Confirm every readiness skill has evidence plus one development area.
D:Three reviewable projects, final capstone readout and follow-up review calendar.
Q:What is the strongest outcome of this roadmap? || A reproducible demonstration that you can move from a customer problem to measured, dependable delivery.
Q:How should you handle concepts you cannot apply from memory? || Retry with a fresh example the next day and record the actual gap.
I:Why should we hire you as an FDE? || Connect real React delivery experience with one customer-facing AI project, its evals, failure decisions, and what you learned about rollout.
I:What would you change for a second customer? || Revalidate workflow and policy, map their data, enforce tenant boundaries and test their specific acceptance criteria.
`;
