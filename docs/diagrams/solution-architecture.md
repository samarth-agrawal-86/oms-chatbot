# AWS solution architecture (draft)

Where each part runs, inside Tapestry's AWS account. Decisions already made are in "Decisions made" in [`roadmap.md`](../roadmap.md). Items still marked **OPEN** depend on Tapestry's answers.

## What is decided and what is assumed

| Item | Status | Source |
|---|---|---|
| The chat is a widget inside Tapestry's OMS dashboard | Decided | roadmap.md, Decisions made |
| All data comes from Sterling, through the Sterling APIs only | Decided | roadmap.md, Decisions made |
| Hosting and tracing use AgentCore and Bedrock services in Tapestry's account | Decided | roadmap.md, Decisions made |
| The agent runs on **AgentCore Runtime** | Decided | roadmap.md, Decisions made |
| Conversation memory uses **AgentCore Memory** | Decided | Project owner |
| Sign-in tokens from the dashboard are validated by **AgentCore Identity** | Assumed. Closes the open identity question if the dashboard can issue a token. | Reference architecture |
| Sterling calls are tools behind **AgentCore Gateway**, each a read-only Lambda | Decided | Project owner |
| Role-to-tool permissions are enforced by **AgentCore Policies** | Decided | Project owner |
| Sterling schema docs and glossary in an AgentCore Knowledge Base | Decided | Project owner |
| The Knowledge Base stores embeddings in **OpenSearch Serverless** and retrieves with hybrid keyword and vector search | Decided. The agent reaches OpenSearch only through the Knowledge Base. | Project owner |
| The reference-data cache is DynamoDB with expiry | Our recommendation, not yet confirmed | Sprint 1 |
| Capacity history is read from the replica | Decided for now. No snapshot job or S3 bucket. | Project owner |

## Diagram

```mermaid
flowchart TB
  user["Ops analyst / customer service"]

  subgraph dashboard["Tapestry OMS dashboard (existing)"]
    widget["Chat widget\nstreamed answers, charts\n(OPEN: how identity and role\nare passed to the agent)"]
  end

  subgraph tapestry["Tapestry AWS account"]
    subgraph run["AgentCore Runtime"]
      identity["AgentCore Identity\nvalidates dashboard token,\nuser and role"]
      api["Agent API\naudit log"]
      policies["AgentCore Policies\nwhich role may call which tool"]
      agent["LangGraph agent\nrouter, tools, investigations"]
    end

    subgraph tools["Tools via AgentCore Gateway"]
      gateway["AgentCore Gateway\ntool registry, rate limits, audit"]
      toollambda["Lambda tools, read-only\nget_order, get_inventory,\nget_capacity ..."]
    end

    subgraph ai["AI services"]
      bedrock["Bedrock models"]
      bguard["Bedrock Guardrails\nprompt attacks, off-topic"]
      acmem["AgentCore Memory\nconversation memory"]
      kb["AgentCore Knowledge Base\nSterling schema docs,\ntable details, glossary\nhybrid keyword and vector search"]
    end

    subgraph data["Data and cache"]
      audit["DynamoDB\naudit log, user feedback"]
      cache["DynamoDB with expiry\nreference-data cache:\nstores, nodes, items"]
      docs["S3\nSterling documents"]
      vectors["OpenSearch Serverless\nembeddings and retrieval index"]
    end

    subgraph ops["Security and observability"]
      secrets["Secrets Manager\nSterling API credentials"]
      kms["KMS\nencrypts S3, OpenSearch, DynamoDB, logs"]
      obs["AgentCore Observability\nagent traces"]
      logs["CloudWatch\nlogs with no customer data,\nusage, accuracy, errors, speed, cost"]
    end
  end

  sterling["IBM Sterling OMS\nread replica via Sterling APIs\n(OPEN: network path from AgentCore)"]

  user --> widget
  widget --> identity
  identity --> api
  api --> agent
  agent --> policies
  agent --> bguard
  agent --> bedrock
  agent --> acmem
  agent --> kb
  docs -. "source documents" .-> kb
  kb --> vectors
  kb -. "embeddings" .-> bedrock
  agent --> cache
  api --> audit
  agent --> gateway --> toollambda --> sterling
  secrets -. "credentials" .-> toollambda
  agent -. "every step" .-> obs
  api --> logs
  agent --> logs
  obs --> logs
```

## Notes

- **Read-only access.** The agent reaches Sterling only through Gateway tools. Each tool Lambda's role has no write permission to any Sterling endpoint. The plan's "advice only" rule is enforced here as well as in code.
- **Guardrails vs Policies.** Bedrock Guardrails screens prompts and topics. AgentCore Policies decides which role may call which tool.
- **Not adopted from the reference.** The API Gateway and front-door Lambda are left out because the widget calls the Runtime directly with the dashboard token. The Strands agent is replaced by our LangGraph agent.- **Customer data.** The model sees only the fields the tools return, and only what Tapestry's security team agreed in Sprint 0. Logs hold question types, tool names, timings and counts, not customer data.
- **Caching.** Prompt caching is a Bedrock setting and needs no extra service. Answers on live orders are never cached; only slow-changing reference data is.
- **Observability.** AgentCore Observability records each agent step. The usage, accuracy, error, speed and cost dashboard is built on its data in CloudWatch (Sprint 4).
- **KMS** has no arrow in the diagram because it applies to every store; the box lists what it encrypts.
- **The widget** lives in Tapestry's dashboard, so the dashboard team owns embedding it. The Full Stack Engineer builds the widget and the agent-side access control.

## Not drawn yet

- **Auth sequence** (Identity, Policies, tool, masking): Sprint 1, once the dashboard's identity hand-off and the masking rules are known.

## What changes when open items land

| Open item | Changes in this diagram |
|---|---|
| Tapestry's IT does not approve AgentCore Runtime | Fallback only: replace the runtime with a container service and add a load balancer in front of the Agent API |
| Dashboard cannot pass identity and role | Identity needs another sign-in provider in front of it, or the Agent API gets its own sign-in step, and the role check moves behind it |
| Tapestry's IT does not approve Gateway or Policies | Tools become plain functions in the agent, and the role check returns to code in the Agent API |
| Sterling documents contain customer data | Remove them from the S3 bucket before indexing, or restrict the Knowledge Base to the fields Tapestry's security team agreed |
| Replica cannot answer capacity-history questions | Add back a daily snapshot: EventBridge Scheduler, a Lambda that reads capacity from Sterling, and an S3 bucket the agent reads |
| Masking required | Add the role-to-masking rules as configuration the agent reads at start-up |
| Conversation memory goes to a LangGraph checkpoint store | The AgentCore Memory box becomes a DynamoDB table |
| Network path to Sterling decided | The arrow from the tool Lambdas to Sterling gets a name (private link, VPN or allow-listed endpoint), and the Lambdas join that VPC |
