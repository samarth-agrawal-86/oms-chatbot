# Sequence diagrams (draft)

## 1. One question, end to end (Sprint 1)

```mermaid
sequenceDiagram
  autonumber
  participant U as User (chat widget)
  participant I as AgentCore Identity
  participant A as Agent API
  participant G as LangGraph agent
  participant P as AgentCore Policies
  participant W as AgentCore Gateway
  participant T as Tool (Lambda)
  participant S as Sterling
  U->>I: "All changes to order #X" + token from the OMS dashboard
  I->>I: Validate token, read user and role
  I->>A: Question + user and role
  A->>G: Question + user
  G->>G: Pull out order number, pick audit tool
  G->>P: May this role call audit?
  P-->>G: Allowed
  G->>W: audit(order=X)
  W->>T: Invoke tool
  T->>S: Read-only Sterling API call
  S-->>T: Records
  T-->>W: Rows + data used
  W-->>G: Rows + data used
  G-->>A: Answer with the data it is based on
  A-->>U: Streamed answer, chart if any
```

## 2. Investigation reaches its limit (Sprint 2, draft)

The agent stops at the step or time limit and reports what it found so far.

```mermaid
sequenceDiagram
  autonumber
  participant U as User
  participant G as Investigation workflow
  participant T as Tools
  participant S as Sterling
  U->>G: "Why is order #X stuck?"
  G->>T: check holds
  T->>S: Read-only call
  S-->>T: No holds
  T-->>G: Rows
  G->>T: check allocation
  T->>S: Read-only call
  S-->>T: Allocation failed at node 5
  T-->>G: Rows
  G->>G: Step limit reached, stop
  G-->>U: Partial findings first, then each step's evidence,\nand what was not checked
```

## 3. Unsafe query blocked (Sprint 4, draft)

```mermaid
sequenceDiagram
  autonumber
  participant U as User
  participant G as Agent
  participant M as Bedrock model
  participant Q as Query checker
  participant S as Sterling read replica
  U->>G: Open question no tool covers
  G->>M: Write a query over the approved tables
  M-->>G: Generated query
  G->>Q: Check query
  alt read-only, approved tables, within limits
    Q-->>G: Pass
    G->>S: Run query
    S-->>G: Rows
    G-->>U: Answer + the query shown
  else delete, update, unapproved table or too large
    Q-->>G: Block, with reason
    G-->>U: Clear message that the query was not run
  end
  Note over Q: Pass or block is recorded in the trace
```
