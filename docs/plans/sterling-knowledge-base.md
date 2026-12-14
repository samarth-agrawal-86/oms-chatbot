# Sterling knowledge base

- **Status:** PLANNED
- **Owner:** Samarth Agrawal <samarth.agrawal.86@gmail.com>
- **Created:** 2026-12-14 IST 17:28:03
- **Last Updated:** 2026-12-14 IST 17:28:03

## 1. Summary

Move the Sterling schema design, table details and glossary into an AgentCore Knowledge Base on OpenSearch Serverless, with hybrid keyword and vector search, so the agent looks them up instead of loading a prompt file. Part of the [AWS scaffold](aws-agentcore-scaffold.md). The documents are arriving now; the roadmap's open question on where they live is a dependency.

## 2. Decisions & Rationale

- **Use a managed Knowledge Base with OpenSearch Serverless as the vector store and hybrid search turned on.**
  - **Why:** schema, table and column names need exact keyword matching as well as meaning-based search. The managed Knowledge Base owns ingestion, chunking and retrieval, and the agent has no direct arrow to OpenSearch.
  - **Alternatives considered:** the agent querying OpenSearch directly. Rejected for now: we would build ingestion and chunking ourselves. It stays as the fallback if managed hybrid search proves too limited, for example for custom ranking.
- **The source documents sit in S3, and customer data is removed before indexing.**
  - **Why:** the documents are Tapestry's and the model should see schema, not customer records.
  - **Alternatives considered:** indexing as received. Rejected: it risks customer data in the index.
- **The embedding model is a Bedrock model, the same service as the answer model.**
  - **Why:** one approval path and one region.
  - **Alternatives considered:** a separate embedding provider. Rejected: another approval and another data path.

## 3. Implementation Plan

### Phase 1: Source bucket and Knowledge Base

- **Problem:** the documents have no home that retrieval can read from.
- **Fix approach:** create the S3 bucket, the OpenSearch Serverless collection and the Knowledge Base with hybrid search on; encrypt with KMS. Confirm managed hybrid search is available in the approved region first.
- **Owner:** AI Architect.
- **Files:** `infra/` definitions.

### Phase 2: Ingest and switch the agent over

- **Problem:** the agent loads table information from a prompt file, which will not fit the real documents.
- **Fix approach:** clean and ingest the documents, then replace the prompt-file load with a Knowledge Base lookup. Keep the prompt file until retrieval passes the checks below.
- **Owner:** AI Engineer 2.
- **Files:** [`bot/prompts/tables.md`](../../bot/prompts/tables.md) is replaced by retrieval; [`bot/agent.py`](../../bot/agent.py) stops loading it into the system prompt.

## 4. Open Questions

- Where do the Sterling documents live, and may they go in git? They are Tapestry's.
- Do the documents contain customer data?
- Is managed hybrid search on OpenSearch Serverless available in the approved region? To be confirmed against the current AWS docs.

## 5. Verification Plan

- A question naming an exact table or column retrieves the right passage.
- A question using a business term from the glossary retrieves the right passage.
- No customer data appears in the index.
- `uv run pytest` stays green; tests keep using a fake retriever.

## 6. Implementation Summary

_(Added after completion.)_
