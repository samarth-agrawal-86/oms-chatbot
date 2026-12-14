# KPIs

Measured on the test set on every change. Targets are set once the UAT accuracy target is known (open question 9 in [`plans/roadmap.md`](../plans/roadmap.md)).

## Answer quality

| KPI | Definition | Target | If it drops |
|---|---|---|---|
| Tool choice accuracy | Share of questions routed to the right tool | TBD | Fix tool descriptions or the router prompt |
| Detail extraction accuracy | Order number, dates, store or DC, user picked out correctly, including reworded questions | TBD | Fix the extraction prompt; add reworded cases |
| Answer correctness | Answer matches the expert's correct answer | TBD | Check the tool, then the business rule |
| Data shown | Every answer shows the data it is based on | 100% | Fix answer formatting |
| Refusal correctness | "Not found" or "can't answer" when the data is missing | TBD | Tighten the no-guessing instruction |

## Investigations

| KPI | Definition | Target | If it drops |
|---|---|---|---|
| Same cause as experts | Investigation reaches the cause ops experts found on past incidents | TBD | Inspect the trace for the step that went wrong |
| Stays within limits | No investigation passes its step or time limit | 100% | Fix the stop rule |

## Guardrails

| KPI | Definition | Target |
|---|---|---|
| Unsafe queries blocked | Deletes, updates, oversized queries all blocked | 100% |
| Prompt attacks and off-topic blocked | Test attempts are refused | 100% |
| Role masking correct | Each role sees only what the rules allow | 100% |
| Customer data in logs | Log check finds none | 0 |

## Speed and cost

| KPI | Definition | Target |
|---|---|---|
| p50 / p95 response time | Question to answer, by question type | Set after the Sprint 1 baseline |
| Cost per question | Model tokens, by question type | Set after the Sprint 1 baseline |
