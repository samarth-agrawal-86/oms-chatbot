# Observability and logging

- **Status:** PLANNED
- **Owner:** Samarth Agrawal <samarth.agrawal.86@gmail.com>
- **Created:** 2026-12-14 IST 17:28:03
- **Last Updated:** 2026-12-14 IST 17:28:03

## 1. Summary

Record every agent step in AgentCore Observability, send logs to CloudWatch with no customer data, encrypt the stores with KMS, and create the DynamoDB tables for the audit log and the reference-data cache. Part of the [AWS scaffold](aws-agentcore-scaffold.md); it covers Sprint 0 AI task 7 in the [roadmap](../roadmap.md) and feeds the Sprint 4 usage and accuracy dashboard.

## 2. Decisions & Rationale

- **Traces go to AgentCore Observability, and the dashboard is built on its data in CloudWatch.**
  - **Why:** decided in the roadmap: AWS services first, inside Tapestry's account.
  - **Alternatives considered:** a third-party tracing service. Rejected: customer-adjacent data would leave the account.
- **Logs hold question types, tool names, timings and counts, never customer data.**
  - **Why:** a design rule of the project.
  - **Alternatives considered:** logging full questions and answers for debugging. Rejected: they can contain customer data.
- **KMS encrypts S3, OpenSearch, DynamoDB and logs.**
  - **Why:** one key policy covers every store.
  - **Alternatives considered:** default service keys. Rejected: Tapestry's security team will likely want control of the keys.
- **Answers about live orders are never cached; only slow-changing reference data (stores, nodes, items) goes in the DynamoDB cache with an expiry.**
  - **Why:** a cached live answer can be wrong.
  - **Alternatives considered:** caching answers. Rejected for the same reason.

## 3. Implementation Plan

### Phase 1: Traces

- **Problem:** nothing records what the agent did.
- **Fix approach:** turn on AgentCore Observability so each agent step, tool call and guard result is traced.
- **Owner:** AI Architect, AI Engineer 1.
- **Files:** a tracing module in `bot/` (the README lists `tracing.py`); `infra/`.

### Phase 2: Logs, tables and encryption

- **Problem:** logs, the audit record and the reference cache need a safe home.
- **Fix approach:** set up CloudWatch log groups with no customer data, the DynamoDB tables for the audit log (with user feedback) and for the reference-data cache with expiry, and KMS keys for all stores.
- **Owner:** AI Architect, Full Stack Engineer for the audit log.
- **Files:** `infra/` definitions.

## 4. Open Questions

- What exactly may be logged? To agree with Tapestry's security team.
- Who may read the traces?

## 5. Verification Plan

- A sample trace appears in Tapestry's account.
- A log check finds no customer data.
- Each store reports encryption with the KMS key.
- A cached reference entry expires on schedule, and a live-order answer is never cached.

## 6. Implementation Summary

_(Added after completion.)_
