# Architecture (draft)

Draft for Sprint 0. Items marked **OPEN** depend on Tapestry's answers (see "Open questions" in [`roadmap.md`](../plans/roadmap.md)).

## Diagrams

- [`diagrams/c4-model.md`](diagrams/c4-model.md): context, containers, and components inside the agent
- [`diagrams/sequence-diagrams.md`](diagrams/sequence-diagrams.md): one question end to end, an investigation reaching its limit, an unsafe query blocked
- [`diagrams/solution-architecture.md`](diagrams/solution-architecture.md): where each part runs in Tapestry's AWS account (redrawn as decisions land)

## Rules the design follows

- **Authorization sits outside the model.** The user's role is checked in code before any tool runs. The model never decides who may see what.
- **Read-only.** No tool has write access to Sterling.
- **Fixed tools first, text-to-SQL second.**
- **Every answer shows the data it came from, and never guesses.**
- **No customer data in logs.**

## Decisions made

See "Decisions made" in [`roadmap.md`](../plans/roadmap.md): no data outside Sterling, Sterling APIs only (no MCP), chat widget inside the OMS dashboard, AgentCore and Bedrock services inside Tapestry's AWS account, and the agent on AgentCore Runtime.

## Decisions pending

| Decision | Owner | Needed by |
|---|---|---|
| Hosting approval for AgentCore Runtime, and approved Bedrock models and region | Tapestry IT | Sprint 0 |
| How the OMS dashboard embeds the widget and passes user identity and role | Tapestry dashboard team, Full Stack | Sprint 0 |
| Network path from AgentCore to the Sterling APIs | Tapestry IT | Sprint 0 |
| Conversation memory: AgentCore Memory or a LangGraph checkpoint store | AI Architect | Sprint 1 |
| Query endpoint or read-only access for text-to-SQL | Tapestry | Sprint 4 |
| Sterling reference documents (schema design, table details, glossary): where they live, and whether they may go in git. They are Tapestry's documents. | Tapestry, AI Architect | Sprint 0 |
| Does the bot read those documents at run time? A prompt file (such as `bot/prompts/tables.md`) if the glossary and approved-table list are small; document search if not. | AI Architect | After we see their size |
| Where the Data Engineer's pieces live: aggregation layer, metric definitions, business calendar (flat modules in `bot/` until there are more than three or four) | AI Architect, Data Engineer | Sprint 1 |
| One `sterling.py`, or a `bot/sterling/` package (one file until it passes about 300 lines) | AI Architect | Sprint 1 |
| Business rules (at risk of cancellation, missed SLA, ...): inside each tool, or one shared `bot/rules.py` so each rule has one definition | AI Architect | Sprint 1 |
| Is the widget code in this repo (`frontend/`) or the dashboard team's repo | Tapestry dashboard team, Full Stack | Sprint 0 |
| `infra/` tooling: Terraform or CDK | AI Architect | Sprint 0 |

## Not drawn yet

- **Auth sequence** (role check, tool, masking): Sprint 1, once the dashboard's identity hand-off and the masking rules are known.
