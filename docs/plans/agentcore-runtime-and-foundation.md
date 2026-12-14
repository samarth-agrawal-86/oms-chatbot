# AgentCore Runtime and foundation

- **Status:** PLANNED
- **Owner:** Samarth Agrawal <samarth.agrawal.86@gmail.com>
- **Created:** 2026-12-14 IST 17:28:03
- **Last Updated:** 2026-12-14 IST 17:28:03

## 1. Summary

Get the team into Tapestry's AWS account, make one Bedrock call, choose the infrastructure tooling, and run the existing LangGraph agent on AgentCore Runtime. This is the first piece of the [AWS scaffold](aws-agentcore-scaffold.md) and covers Sprint 0 AI tasks 1 and 2 in the [roadmap](../roadmap.md). Every other scaffold plan builds on it.

## 2. Decisions & Rationale

- **Host the agent on AgentCore Runtime.**
  - **Why:** decided in the roadmap: AWS services first, inside Tapestry's account.
  - **Alternatives considered:** a container service behind a load balancer. Kept only as the fallback if Tapestry's IT does not approve Runtime.
- **The Runtime entrypoint is a thin wrapper that only calls the graph.**
  - **Why:** the bot must keep running from `ask.py` and the tests against the fake Sterling, with no AWS needed.
  - **Alternatives considered:** putting agent logic in the entrypoint. Rejected: it would tie tests to AWS.
- **All AWS pieces are created as code under `infra/`.**
  - **Why:** the same setup can be rebuilt in another account, and reviewers see what changed.
  - **Alternatives considered:** console setup. Rejected: not repeatable and not reviewable.

## 3. Implementation Plan

### Phase 1: Account access and a Bedrock call

- **Problem:** nothing starts until the team can reach Bedrock and AgentCore in Tapestry's account.
- **Fix approach:** get access, confirm the approved models and region, make one test call. Choose Terraform or CDK in this phase.
- **Owner:** AI Engineer 1; AI Architect for the tooling choice.
- **Files:** new `infra/`; [`bot/config.py`](../../bot/config.py) gains the model ID and region.

### Phase 2: Deploy a sample agent on Runtime

- **Problem:** the agent only runs locally.
- **Fix approach:** package the graph as a Runtime entrypoint, build the container image, and deploy a sample agent.
- **Owner:** AI Architect, AI Engineer 1.
- **Files:** new `app.py` and `Dockerfile`, wrapping [`bot/graph.py`](../../bot/graph.py).

## 4. Open Questions

- Does Tapestry's IT approve AgentCore Runtime?
- Which Bedrock models and region are approved?
- Terraform or CDK for `infra/`? Needed before Phase 1 ends.

## 5. Verification Plan

- One successful call to an approved model from our environment.
- A sample LangGraph agent answers a question in Tapestry's account.
- `uv run pytest` stays green: the wrapper only calls into `bot/`.

## 6. Implementation Summary

_(Added after completion.)_
