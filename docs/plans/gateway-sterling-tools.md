# Gateway and Sterling tools

- **Status:** PLANNED
- **Owner:** Samarth Agrawal <samarth.agrawal.86@gmail.com>
- **Created:** 2026-12-14 IST 17:28:03
- **Last Updated:** 2026-12-14 IST 17:28:03

## 1. Summary

Put Sterling behind AgentCore Gateway as read-only Lambda tools, starting with one: order lookup. The agent reaches Sterling only this way. Part of the [AWS scaffold](aws-agentcore-scaffold.md). The real tool set (audit, capacity, inventory and the rest) follows in the Sprint 1 tool tasks of the [roadmap](../roadmap.md) and reuses this path.

## 2. Decisions & Rationale

- **Each Sterling call is a read-only Lambda behind Gateway. The tool logic stays plain functions in `bot/`, and the Lambda handler is a thin wrapper.**
  - **Why:** read-only is enforced by the Lambda's IAM role as well as in code. Tests and `ask.py` keep running locally against the fake Sterling.
  - **Alternatives considered:** in-process functions in the agent. Rejected: no tool registry, no per-tool permissions, and no enforcement outside the model's own process.
- **Sterling credentials live in Secrets Manager and only the tool Lambdas read them.**
  - **Why:** the agent never holds them.
  - **Alternatives considered:** environment variables. Rejected: they end up in configuration and logs.
- **Capacity history is read from the replica, with no snapshot job.**
  - **Why:** decided by the project owner for now.
  - **Alternatives considered:** a daily snapshot (scheduler, Lambda, S3). It is the fallback in the [solution architecture](../diagrams/solution-architecture.md).

## 3. Implementation Plan

### Phase 1: Network path and credentials

- **Problem:** the tool Lambdas must reach the Sterling APIs from inside Tapestry's account.
- **Fix approach:** agree the path with Tapestry IT (private link, VPN or an allow-listed endpoint), place the Lambdas in that network, and store the credentials in Secrets Manager.
- **Owner:** Data Engineer, with Tapestry IT.
- **Files:** `infra/` network and secret definitions.

### Phase 2: One Lambda tool registered in Gateway

- **Problem:** nothing yet registers a tool or runs one outside the agent's process.
- **Fix approach:** wrap the order lookup in a Lambda handler, register it in Gateway with a clear description, and give the Lambda role no write permission.
- **Owner:** AI Engineer 2, Data Engineer.
- **Files:** new Lambda handler wrapping [`bot/sterling.py`](../../bot/sterling.py); tool definition in `infra/`.

## 4. Open Questions

- Which network path will the Lambdas use to reach Sterling?
- Are Sterling API access and sample responses available? Without them the Lambda can only be tested against the fake.

## 5. Verification Plan

- The agent on Runtime fetches a sample order through Gateway.
- A write attempt from the Lambda's role is refused.
- A unit test shows the tool logic returns the same result through the handler and through `ask.py`.
- `uv run pytest` stays green.

## 6. Implementation Summary

_(Added after completion.)_
