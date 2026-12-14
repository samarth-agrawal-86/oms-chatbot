# AgentCore Memory

- **Status:** PLANNED
- **Owner:** Samarth Agrawal <samarth.agrawal.86@gmail.com>
- **Created:** 2026-12-14 IST 17:28:03
- **Last Updated:** 2026-12-14 IST 17:28:03

## 1. Summary

Give the agent conversation memory so follow-up questions work. Part of the [AWS scaffold](aws-agentcore-scaffold.md); it needs the agent running on Runtime from [AgentCore Runtime and foundation](agentcore-runtime-and-foundation.md). It supports the conversation-memory work in Sprint 1 of the [roadmap](../roadmap.md).

## 2. Decisions & Rationale

- **Conversation memory uses AgentCore Memory.**
  - **Why:** decided by the project owner. It is managed, and it keeps the memory inside Tapestry's account.
  - **Alternatives considered:** a LangGraph checkpoint store in DynamoDB. Kept only as the fallback if Memory is not approved.
- **Memory is keyed by user and session.**
  - **Why:** one user's follow-ups must never see another user's conversation.
  - **Alternatives considered:** a shared memory per role. Rejected: it mixes customers' data across users.

## 3. Implementation Plan

### Phase 1: Connect the graph to Memory

- **Problem:** each question starts fresh today; the agent is built without memory.
- **Fix approach:** read the session's earlier turns before the agent runs and write the new turn after. Settle with Tapestry's security team what is stored and for how long, since conversations can hold customer data.
- **Owner:** AI Engineer 1.
- **Files:** [`bot/agent.py`](../../bot/agent.py) and [`bot/graph.py`](../../bot/graph.py).

## 4. Open Questions

- What may Memory store, and for how long?
- Does the user's identity from Identity give a stable key for the memory?

## 5. Verification Plan

- A follow-up such as "and who changed it?" resolves against the previous question.
- A second user's session cannot read the first user's turns.
- Stored turns hold no more than the agreed fields.
- `uv run pytest` stays green; tests keep using a fake memory.

## 6. Implementation Summary

_(Added after completion.)_
