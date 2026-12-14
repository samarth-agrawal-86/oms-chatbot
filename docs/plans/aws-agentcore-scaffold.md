# AWS AgentCore scaffold

- **Status:** PLANNED
- **Owner:** Samarth Agrawal <samarth.agrawal.86@gmail.com>
- **Created:** 2026-12-14 IST 17:26:21
- **Last Updated:** 2026-12-14 IST 17:28:03

## 1. Summary

The overview and build order for the AWS side of the bot inside Tapestry's account. The detail is in one plan per piece, listed below. The target is the [solution architecture](../diagrams/solution-architecture.md). The scaffold is done when one question travels the whole path: token checked, role checked, tool called through Gateway, answer shown with its data, and the trace recorded. It covers the Sprint 0 AWS tasks in the [roadmap](../roadmap.md) and the groundwork the Sprint 1 agent and tool tasks build on. It does not build the real tools, the router or the evals.

## 2. Decisions & Rationale

Decisions that span the pieces. Each piece's own plan records its specific decisions.

- **Use AgentCore and Bedrock services for each concern.**
  - **Why:** the roadmap says AWS services first, inside Tapestry's account, wherever they exist.
  - **Alternatives considered:** a container service with our own sign-in, tool registry and trace store. Rejected: more to build and maintain, and none of it is the product.
- **Every AWS wrapper is thin and calls plain code in `bot/`.**
  - **Why:** tests and `ask.py` keep running locally against the fakes, with no AWS needed.
  - **Alternatives considered:** logic inside the AWS handlers. Rejected: it ties tests to AWS.
- **Nothing in this scaffold writes to Sterling.**
  - **Why:** the bot is read-only and advice-only, enforced by IAM as well as in code.
  - **Alternatives considered:** none.

## 3. Implementation Plan

Build in this order. Each piece has its own plan.

1. [AgentCore Runtime and foundation](agentcore-runtime-and-foundation.md): account access, Bedrock call, `infra/` tooling, sample agent on Runtime.
2. [Gateway and Sterling tools](gateway-sterling-tools.md): read-only Lambda tools behind Gateway, network path, credentials. Needs 1.
3. [Identity and Policies](identity-and-policies.md): token validation and role-to-tool permissions. Needs 2 to have something to protect.
4. [AgentCore Memory](agentcore-memory.md): follow-up questions. Needs 1.
5. [Sterling knowledge base](sterling-knowledge-base.md): schema documents and glossary in OpenSearch Serverless with hybrid search. Needs the Sterling documents.
6. [Observability and logging](observability-and-logging.md): traces, logs without customer data, KMS, DynamoDB tables. Can start after 1.

Pieces 4, 5 and 6 can run in parallel once 1 is done.

## 4. Open Questions

The ones that block more than one piece. The rest are in each plan.

- Does Tapestry's IT approve AgentCore Runtime, Gateway and Policies? If not, the fallbacks in the solution architecture apply.
- How does the dashboard issue the token and carry the role?
- Which network path will the tool Lambdas use to reach Sterling?
- Which Bedrock models and region are approved?
- Terraform or CDK for `infra/`?

## 5. Verification Plan

- Each piece's own plan has its checks, run in Tapestry's account.
- **End to end:** one question through the whole path: valid token, allowed role, Gateway tool call, Knowledge Base lookup, answer with its data, and a trace. Then the same question with an invalid token and with a role that lacks permission, both refused.
- `uv run pytest` stays green after every piece.
- Run the security reviewer before any commit that touches `infra/`.

## 6. Implementation Summary

_(Added after completion.)_
