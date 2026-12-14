# AWS solution architecture (draft)

Where each part runs, inside Tapestry's AWS account. Decisions already made are in "Decisions made" in [`roadmap.md`](../../plans/roadmap.md). Items still marked **OPEN** depend on Tapestry's answers.

## What is decided and what is assumed

| Item | Status | Source |
|---|---|---|
| The chat is a widget inside Tapestry's OMS dashboard | Decided | roadmap.md, Decisions made |
| All data comes from Sterling, through the Sterling APIs only | Decided | roadmap.md, Decisions made |
| Hosting and tracing use AgentCore and Bedrock services in Tapestry's account | Decided | roadmap.md, Decisions made |
| The agent runs on **AgentCore Runtime** | Decided. Hosting approval from Tapestry's IT is still open. | roadmap.md, Decisions made |
| Conversation memory uses **AgentCore Memory** | Assumed, same reason. Could be a LangGraph checkpoint store instead. | Sprint 1 |
| The reference-data cache is DynamoDB with expiry | Our recommendation, not yet confirmed | Sprint 1 |
| Daily capacity snapshots are stored in S3 | Assumed. Drops out if the replica already holds capacity history. | Sprint 0 |

## Diagram

```mermaid
flowchart TB
  user["Ops analyst / customer service"]

  subgraph dashboard["Tapestry OMS dashboard (existing)"]
    widget["Chat widget\nstreamed answers, charts"]
    dashauth["Dashboard sign-in\n(OPEN: how identity and role\nare passed to the agent)"]
  end

  subgraph tapestry["Tapestry AWS account"]
    subgraph run["AgentCore Runtime"]
      api["Agent API\nrole check in code, audit log"]
      agent["LangGraph agent\nrouter, tools, investigations"]
    end

    subgraph ai["AI services"]
      bedrock["Bedrock models\n(OPEN: approved models and region)"]
      bguard["Bedrock Guardrails\nprompt attacks, off-topic"]
      acmem["AgentCore Memory\nconversation memory"]
    end

    subgraph data["Data and cache"]
      audit["DynamoDB\naudit log, user feedback"]
      cache["DynamoDB with expiry\nreference-data cache:\nstores, nodes, items"]
      snap["S3\ndaily capacity snapshots"]
    end

    subgraph jobs["Scheduled work"]
      sched["EventBridge Scheduler"]
      snaplambda["Lambda\ncapacity snapshot"]
    end

    subgraph ops["Security and observability"]
      secrets["Secrets Manager\nSterling API credentials"]
      kms["KMS\nencrypts S3, DynamoDB, logs"]
      obs["AgentCore Observability\nagent traces"]
      logs["CloudWatch\nlogs with no customer data,\nusage, accuracy, errors, speed, cost"]
    end
  end

  sterling["IBM Sterling OMS\nread replica via Sterling APIs\n(OPEN: network path from AgentCore)"]

  user --> widget
  dashauth -. "verified identity and role" .-> api
  widget --> api
  api --> agent
  agent --> bguard
  agent --> bedrock
  agent --> acmem
  agent --> cache
  api --> audit
  agent --> sterling
  secrets -. "credentials at start-up" .-> agent
  sched --> snaplambda --> sterling
  snaplambda --> snap
  agent --> snap
  agent -. "every step" .-> obs
  api --> logs
  agent --> logs
  obs --> logs
```

## Notes

- **Read-only access.** The agent's role has no write permission to any Sterling endpoint. The plan's "advice only" rule is enforced here as well as in code.
- **Customer data.** The model sees only the fields the tools return, and only what Tapestry's security team agreed in Sprint 0. Logs hold question types, tool names, timings and counts, not customer data.
- **Caching.** Prompt caching is a Bedrock setting and needs no extra service. Answers on live orders are never cached; only slow-changing reference data is.
- **Observability.** AgentCore Observability records each agent step. The usage, accuracy, error, speed and cost dashboard is built on its data in CloudWatch (Sprint 4).
- **KMS** has no arrow in the diagram because it applies to every store; the box lists what it encrypts.
- **The widget** lives in Tapestry's dashboard, so the dashboard team owns embedding it. The Full Stack Engineer builds the widget and the agent-side access control.

## What changes when open items land

| Open item | Changes in this diagram |
|---|---|
| Tapestry's IT does not approve AgentCore Runtime | Fallback only: replace the runtime with a container service and add a load balancer in front of the Agent API |
| Dashboard cannot pass identity and role | The Agent API needs its own sign-in step, and the role check moves behind it |
| Capacity history already on the replica | The snapshot Lambda, schedule and S3 bucket drop out |
| Masking required | Add the role-to-masking rules as configuration the agent reads at start-up |
| Conversation memory goes to a LangGraph checkpoint store | The AgentCore Memory box becomes a DynamoDB table |
| Network path to Sterling decided | The Sterling arrow gets a name (private link, VPN or allow-listed endpoint) |
