# C4 model (draft)

Items marked **OPEN** depend on Tapestry's answers (see "Open questions" in [`roadmap.md`](../roadmap.md)). Decisions already made are in "Decisions made" in the same file.

## Level 1: Context

```mermaid
flowchart LR
  user["Ops analyst / customer service"] --> dash["OMS dashboard\n(chat widget)"]
  dash --> bot["OMS AI Data Analyst"]
  bot --> sterling["IBM Sterling OMS\n(read replica via Sterling APIs)\nall data comes from here"]
  bot --> bedrock["AWS Bedrock\n(LLM, provided by Tapestry)"]
```

## Level 2: Containers

```mermaid
flowchart TB
  ui["Chat widget inside the OMS dashboard\n(passes user identity and role)"] --> identity["AgentCore Identity\nvalidates the token"]
  identity --> api["Agent API\n(audit log)"]
  api --> agent["LangGraph agent\nrouter, investigations"]
  agent --> memory["AgentCore Memory\nconversation memory"]
  agent --> policies["AgentCore Policies\nrole-to-tool permissions"]
  agent --> kb["AgentCore Knowledge Base\nschema docs, glossary\n(OpenSearch Serverless, hybrid search)"]
  agent --> gateway["AgentCore Gateway"]
  gateway --> tools["Tools, read-only Lambdas\nauditing, capacity, orders, inventory,\ncustomers, payments, metrics"]
  agent --> t2s["Text-to-SQL\n(Sprint 4, checked read-only)"]
  agent --> llm["Bedrock models"]
  tools --> src["Sterling APIs"]
  t2s --> guard["Query checks"]
  guard --> src
  agent --> trace["Tracing\n(AgentCore Observability)"]
```

## Level 3: Components inside the agent

Each box maps to a workstream in the plan, so the team can see where its code lives.

```mermaid
flowchart TB
  q["Question + user role"] --> inguard["Input guardrails\nprompt attacks, off-topic\n(Guardrails)"]
  inguard --> extract["Detail extraction\norder number, dates, store or DC\n(Agent core)"]
  extract --> router["Router\npicks a tool, a workflow or text-to-SQL\n(Agent core)"]
  memory["Conversation memory\nAgentCore Memory, follow-ups\n(Agent core)"] <--> router
  kb["Knowledge Base\nschema docs, glossary\n(Agent core)"] --> router

  router --> rolecheck["Role check\nAgentCore Policies, before any tool runs\n(Guardrails)"]
  rolecheck --> tools["Fixed tools\naudit, capacity, order search, inventory,\ncustomer, payment, metrics\n(Agent tools)"]
  rolecheck --> flows["Investigations and recommendations\nstep limit and time limit\n(Agent workflows)"]
  rolecheck --> t2s["Text-to-SQL\nSprint 4 (Text-to-SQL)"]

  flows --> tools
  kb --> t2s
  t2s --> qcheck["Query checker\nread-only, approved tables,\nrow and time limit\n(Guardrails)"]
  qcheck --> sterling["Sterling APIs\n(OPEN: query endpoint for text-to-SQL)"]
  tools -- "via AgentCore Gateway" --> sterling

  tools --> answer["Answer builder\nconclusion first, data shown,\nmasking by role\n(Guardrails)"]
  flows --> answer
  t2s --> answer
  answer --> out["Answer + chart data"]

  router -. "every step" .-> trace["Tracing\n(AgentCore Observability)"]
  tools -. "every step" .-> trace
  flows -. "every step" .-> trace
  qcheck -. "pass or block" .-> trace
```
