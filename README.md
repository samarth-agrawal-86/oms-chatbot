# oms-bot: Tapestry OMS AI Data Analyst

A chat-based AI data analyst for Tapestry's IBM Sterling Order Management System. Business users ask questions in plain English: retrieve orders, get insights, investigate causes. The bot is read-only and advice-only.

The plan, scope and sprint order are in [`docs/roadmap.md`](docs/roadmap.md). The design is in the diagrams in [`docs/diagrams/`](docs/diagrams/): the C4 model, sequence diagrams and the AWS solution architecture.

## Layout

One Python package, `bot/`, with one module per job, following stage 04 of the learning repo (`support-bot-04-safe-actions`). The core loop is written and tested against a fake model and a fake Sterling: one question, one `run_sql` tool, input and output checks. The rest is empty on purpose and each folder is filled in as its sprint comes up. Tables in `bot/prompts/tables.md` are fake placeholders until the Sterling schema documents are read.

```
oms-bot/
├── bot/                       the bot, as one Python package
│   ├── config.py              every setting and limit in one place: model, step limit, row limit
│   ├── state.py               what the graph carries for one question; shared dependencies
│   ├── graph.py               the steps and the order they run in
│   ├── agent.py               builds the tool-calling agent
│   ├── guards.py              input checks and output checks
│   ├── llm.py                 Bedrock model setup, the answer form, prompt loading
│   ├── tracing.py             traces and eval scores (AgentCore Observability)
│   ├── sterling.py            the one place that talks to Sterling, read-only (a fake SQLite file for now)
│   ├── tools/                 one file per tool: audit.py, capacity.py, orders.py, ... (deployed as read-only Lambdas behind AgentCore Gateway)
│   ├── workflows/             multi-step investigations and recommendations (Sprints 2-3)
│   └── prompts/               prompts as Markdown files the team can review
├── data/sterling/             fake Sterling responses for offline work and tests
├── evals/                     test questions, runner, judge, KPI definitions
├── tests/                     unit tests with a fake model and a fake Sterling client
├── docs/                      project documentation
│   ├── roadmap.md             scope, sprints, decisions, open questions
│   ├── diagrams/              C4 model, sequence diagrams, AWS solution architecture
│   └── plans/                 one plan per piece of work, house style
├── frontend/                  chat widget for the OMS dashboard
├── infra/                     AWS resources as code: Runtime, Gateway, Identity, Policies, Memory, Knowledge Base, OpenSearch (Sprint 0 onward)
├── app.py                     AgentCore Runtime entrypoint: /ping and /invocations (Sprint 0)
├── Dockerfile                 ARM64 image for AgentCore Runtime (Sprint 0)
├── ask.py                     ask the bot a question from the command line (needs AWS credentials)
└── pyproject.toml             libraries and test settings, used by uv
```

## Run

```
uv sync                   # once: creates .venv
uv run pytest             # tests use a fake model and a fake Sterling; no AWS needed
uv run python -m bot.graph   # prints the graph as a Mermaid diagram
```

`bot/` holds no AWS hosting code: `app.py` is a thin wrapper that calls `bot/graph.py`, so the bot also runs from `ask.py` and from tests.

**Left out from stage 04:** help-doc search, the write path (action tools, approval, idempotency) because oms-bot is read-only and advice-only, the human handoff step, and the `learn/` lessons.

Open structure decisions are in "Open questions" in [`docs/roadmap.md`](docs/roadmap.md).

## Design rules

- **Authorization sits outside the model.** AgentCore Policies checks the user's role before any tool runs. The model never decides who may see what.
- **Read-only.** No tool has write access to Sterling.
- **Fixed tools first, text-to-SQL second.**
- **Every answer shows the data it came from, and never guesses.**
- **No customer data in logs.**

## Conventions

- **Minimal, explicit code.** Write only what the project uses. No unused flexibility, no factories, dispatch tables or `**kwargs` unpacking, no handling of cases that don't exist.
- **A function earns its place.** It has more than one caller, is tested on its own, hides a messy detail, or sits on a real boundary (file or API calls versus logic). A step used once is written inline, so the code reads top to bottom.
- **Plain `if` and `for` loops,** not comprehensions or one-line tricks.
- **Name every argument in calls,** for example `retriever=`, `name=`, `model=`.
- **Docs are guides, not specs.** They hold the audience, rules, decisions and open questions. Build detail belongs in the code. Update a doc when the guidance changes, not for every code change.
- Config comes from environment variables. Secrets never go in git; see `.gitignore`.
- Real Sterling responses and customer data stay out of git. Use fake data for tests.
- Commit format: `<type>: <description>` (feat, fix, refactor, docs, test, chore).
