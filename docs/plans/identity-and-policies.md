# Identity and Policies

- **Status:** PLANNED
- **Owner:** Samarth Agrawal <samarth.agrawal.86@gmail.com>
- **Created:** 2026-12-14 IST 17:28:03
- **Last Updated:** 2026-12-14 IST 17:28:03

## 1. Summary

Know who the user is and what their role may do, outside the model. AgentCore Identity validates the dashboard's token and passes user and role to the agent. AgentCore Policies maps each role to the tools it may call. Part of the [AWS scaffold](aws-agentcore-scaffold.md). It needs the tool path from [Gateway and Sterling tools](gateway-sterling-tools.md) to have something to protect.

## 2. Decisions & Rationale

- **Role-to-tool permissions live in AgentCore Policies. Bedrock Guardrails stays for prompt attacks and off-topic questions.**
  - **Why:** they answer different questions: who may call which tool, and what may be asked. The model never decides who may see what.
  - **Alternatives considered:** the role check in the Agent API code. Kept only as the fallback if Tapestry's IT rejects Policies.
- **Identity validates the dashboard token. Marked Assumed, not Decided.**
  - **Why:** it only works if the dashboard can issue a token Identity accepts, which is still open.
  - **Alternatives considered:** the Agent API does its own sign-in. Kept as the fallback; the role check then sits behind it.
- **The widget calls the Runtime directly with the dashboard token, with no API Gateway or front-door Lambda.**
  - **Why:** the extra layer adds nothing here.
  - **Alternatives considered:** the reference architecture's API Gateway and Lambda front door. Left out.

## 3. Implementation Plan

### Phase 1: Identity

- **Problem:** the agent cannot tell who is asking.
- **Fix approach:** configure Identity to validate the dashboard token and pass user and role on to the agent.
- **Owner:** AI Architect; Full Stack Engineer for the dashboard side.
- **Files:** `infra/` identity definitions; role handling in the Agent API.

### Phase 2: Policies

- **Problem:** any signed-in user could call any tool.
- **Fix approach:** write Policies that map the ops analyst and customer-service roles to the tools each may call, and refuse before the tool runs.
- **Owner:** AI Architect, AI Engineer 2.
- **Files:** `infra/` policy definitions.

## 4. Open Questions

- How does the dashboard issue the token and carry the role? This decides whether Identity works as drawn.
- Does Tapestry's IT approve Identity and Policies?
- Is customer data masked by role? Pending Tapestry's answer; if yes, the masking rules become configuration the agent reads at start-up.

## 5. Verification Plan

- A call without a valid token is rejected.
- A role without permission for a tool is refused before the tool runs.
- A role with permission gets the tool result.
- The audit log records the user, role, tool and outcome, with no customer data.

## 6. Implementation Summary

_(Added after completion.)_
