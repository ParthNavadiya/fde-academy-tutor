# KnowledgeMind AI — Days 8–14
Customer: a fictional company with policy documents and internal FAQs.
Outcome: explain questions with correct evidence; abstain when facts are absent; no cross-tenant retrieval.
1. Create sample docs (leave policy, escalation policy, ticket SLA, outdated versions) and two tenant identities. Define 10 questions and expected document IDs or abstention.
2. /documents accepts approved local files. Parse content, chunk by section, store doc ID, chunk, tenant, version and access metadata. Reimport must replace old version.
3. Develop exact lexical search first, then implement embeddings/pgvector. Evaluate recall@3 on the same 10 questions. Add hybrid fusion and compare.
4. /ask accepts authorized query, retrieves approved evidence, passes it to local model with citation instructions. Validate returned reference IDs, show supporting excerpts, refuse if no relevant evidence.
5. React: document list, query form, cited answer, loading/empty/error states. Write tests for unauthorized docs, stale versions, malicious text, absent evidence.
6. Demo and README: architecture, assumptions, actual recall/latency, security limitations, sample run and rollback to keyword lookup.
Stretch: reranker and metadata filters. Do not promise all generated answers are correct.
