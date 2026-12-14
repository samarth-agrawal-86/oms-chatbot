# Tapestry OMS AI Data Analyst

## Project context

- **Goal:** a chat-based AI data analyst that lets business users ask questions about the Order Management System (OMS) in plain English: retrieve orders, get order insights, and investigate causes.
- **Client:** Tapestry
- **OMS:** IBM Sterling
- **Data access:** read replica, exposed to us through APIs
- **LLM provider:** AWS Bedrock, provided by Tapestry
- **Users:** ops analysts and customer service (more details to come)
- **Real project, real data**
- **Priority:** the client suggested a sprint order (see "Client's suggested sprint order"); our plan follows it with three changes

## Decisions made

Decided 14 Dec 2026.

- **No data outside Sterling.** Every answer comes from Sterling's data. Capacity data and ESB drop times are expected there too; Sprint 0 confirms the fields.
- **Sterling APIs only.**
- **Chat is a widget inside the OMS dashboard.** Not Teams and not a standalone app.
- **AWS services first.** Tracing, hosting and the rest of the agent stack use AgentCore and Bedrock services inside Tapestry's AWS account wherever they exist.
- **The agent runs on AgentCore Runtime.** Hosting approval from Tapestry's IT and security is still needed (see open question 5).

## Team

| Role | Owns |
|---|---|
| AI Architect | Technical design and key decisions: agent framework, model choice, guardrails, data security, caching and speed |
| AI Engineer 1 | Agent design: routing questions, multi-step investigations, conversation memory, prompts, tracing, speed and cost |
| AI Engineer 2 | Agent tools, accuracy testing, text-to-SQL for open questions, guardrails |
| Data Engineer | API integration, Sterling data mapping, metric definitions, history and aggregation layer, business calendar |
| Full Stack Engineer | Chat widget inside the OMS dashboard, passing the user's identity and role to the agent, access control, audit logging, charts, deployment |

## Client requirements (as given)

1. **Cancellation analysis** (Diagnostic)
   - Cancellations by order capture time and race conditions
   - Recommend inventory transfers to optimize fulfilment
   - Orders above $500 at risk of cancelling
2. **Backorder analysis** (Diagnostic)
   - Dirty node and safety-stock clean-up recommendations
   - How many orders are at risk of cancellation in the next X hours
   - Why was order #WCPXXXX not allocated inventory
   - Items with allocation conflicts across multiple orders
3. **Store and DC capacity** (Retrieval)
   - Stores at risk of running out of capacity based on order volume
   - Current capacity utilization across all DCs
   - Capacity snapshots and trend over time
4. **Root cause analysis** (Diagnostic)
   - What is causing the increase in backorder count today; were the morning full syncs healthy
   - Why are eCOMM / Aptos / SOM / COM orders slower: compare ESB drop into OMS vs OMS release time
   - Trace back why order #X is stuck or delayed
5. **Customer order history** (Retrieval)
   - Complete order journey for a customer email or phone
   - Previous cancellations or returns for this customer
   - Average order value and order frequency
   - Customers with multiple failed payment attempts
6. **Payments & reconciliation** (Diagnostic)
   - Potential fraud: gift-card orders created then cancelled to generate new GCs on the same billing details
   - Total value of orders pending payment capture
   - Orders with partial refunds and their reasons
7. **Natural language querying** (Agentic)
   - Orders above $500 at risk of cancelling
   - Promised for today but not yet shipped (missed SLAs)
   - Customers who ordered product X but received Y
   - Complex ranges: Black Friday to Cyber Monday promo categories
8. **Comparative analysis** (Retrieval)
   - Today's order metrics vs same day last week / month / year
   - How fulfilment performance differs across warehouses
   - Brand and channel comparisons
9. **Compliance & audit trail** (Retrieval)
   - All modifications made to order #X and by whom
   - Audit report for orders in a date range
   - Price overrides done by associates
   - All manual interventions on an order

31 questions in total. "Orders above $500 at risk of cancelling" appears twice (sections 1 and 7), so there are 30 unique questions.

## Approach

- **Three kinds of work:** lookups (one known query), investigations (several checks in a row, each deciding the next), and open questions (the bot writes new queries).
- **Fixed tools first, free-form SQL second.** Known questions get tested, reliable tools. Text-to-SQL only covers the long tail, with read-only access and the query shown with every answer.
- **Investigations before recommendations.** A recommendation is only as good as the investigation under it, so recommendations come one sprint after the investigations they depend on.
- **The order timeline is the backbone.** Order trace, allocation explanation, audit trail, manual interventions and customer journey all start from it. The Sprint 1 audit trail builds it.
- **Recommendations are advice only.** The bot never changes OMS data.

## Client's suggested sprint order

- **Sprint 1:** store capacity, compliance and audit trail
- **Sprint 2:** cancellation, backorder, root cause analysis part 1
- **Sprint 3:** customer order history and behaviour, payments and financial reconciliation, root cause analysis part 2
- **Sprint 4:** comparative analysis, natural language query

**Our response:** accept the structure, with three changes.

1. **Recommendations move from Sprint 2 to Sprint 3.** "Recommend inventory transfers" and "dirty node / safety-stock clean-up" need the cancellation and backorder investigations to be right first.
2. **The capacity trend moves from Sprint 1 to Sprint 4.** A trend needs history. Daily snapshots start in Sprint 1 and give about 10 weeks of data by Sprint 4. (If the replica already holds capacity history, the trend can stay in Sprint 1.)
3. **We define RCA part 1 and part 2.** Part 1 (Sprint 2) covers the order trace and the backorder increase, which fit with backorder work. Part 2 (Sprint 3) covers "why are orders slower", which needs the ESB drop time for each order from Sterling's data (field confirmed in Sprint 0).

**Fallback:** if Sprint 0 shows capacity data isn't available by week 2, swap capacity (Sprint 1) with customer order history (Sprint 3) so the Sprint 1 demo stays full.

## AI workstreams

Every AI task in the sprint plan belongs to one of these workstreams. Effort in the sprint tables is in person-days, all owners combined, and is a rough estimate for the team to confirm.

| # | Workstream | In plain terms |
|---|---|---|
| 1 | Agent core | The assistant understands the question, picks the right tool and remembers the conversation |
| 2 | Agent tools | The tools the agent uses to fetch orders, inventory, capacity, payments and metrics from Sterling's APIs, with Tapestry's business rules built in |
| 3 | Agent workflows | Multi-step checks where each step decides the next: root-cause investigations, the gift-card fraud check, recommendations, and combining tools when no single tool fits |
| 4 | Text-to-SQL | Answers questions no tool covers by writing a database query, checked as read-only and safe before it runs |
| 5 | Guardrails | Read-only access, blocking prompt attacks and off-topic requests, checking every generated query, no customer data in logs, no guessing, advice only, and customer-data masking if Tapestry requires it |
| 6 | Evals | The test set every change runs against, and the accuracy report |
| 7 | Observability | Tracing every step the agent takes, user feedback on answers, and a dashboard of usage, accuracy, errors, speed and cost |
| 8 | Performance | Response time and cost per question, model choice, caching, faster investigations |

## Sprint plan

| Sprint | Weeks | Focus |
|---|---|---|
| Sprint 0 | 1 | Access and setup |
| Sprint 1 | 2–4 | Capacity and audit trail |
| Sprint 2 | 5–7 | Cancellation, backorder, RCA part 1 |
| Sprint 3 | 8–10 | Customers, payments, RCA part 2, cancellation and backorder recommendations |
| Sprint 4 | 11–13 | Comparisons and open questions |
| Hardening | 14 | |
| UAT prep | 15 | |
| UAT | 16 | |

Each sprint ends with a demo to the client.

### Sprint 0 (Week 1): Access and setup

- API access, AWS Bedrock access and hosting approval, definitions workshop, collecting real questions from users
- Confirm how capacity data and the ESB drop time are read through the APIs, whether the replica holds capacity history, and whether the APIs support totals across many records

#### Prerequisites

| # | Prerequisite | Blocks |
|---|---|---|
| 1 | AWS account access for the team, with Bedrock and AgentCore enabled | Agent core, Observability |
| 2 | Sterling API documentation and sample responses | Agent tools |
| 3 | Ops and customer-service experts booked for 2–3 hours a week through week 15, starting with the definitions workshop and question collection | Agent tools, Evals |
| 4 | A named contact in Tapestry's security team | Guardrails |
| 5 | Confirmation from Tapestry whether customer data must be masked based on the user's role | Guardrails |
| 6 | A named contact for the OMS dashboard, and how the widget is embedded and passes the user's identity and role to the agent | Chat widget, Guardrails |

#### AI tasks

| # | Workstream | Tasks | Owner | Keeping Track | Effort (days) |
|---|---|---|---|---|---|
| 1 | Agent core | Get AWS Bedrock working from our environment: approved models, region and one test call | AI Engineer 1 | One successful call to an approved model from our environment | 1 |
| 2 | Agent core | Set up LangGraph as the agent framework and run a sample agent on AgentCore Runtime inside Tapestry's AWS account | AI Architect, AI Engineer 1 | A sample LangGraph agent runs in Tapestry's account | 1 |
| 3 | Agent tools | Go through the Sterling API documentation and sample responses, map each of the 30 client questions to the API that can answer it, and send the list of gaps to Tapestry | AI Engineer 2, Data Engineer | All 30 questions mapped; gap list sent to Tapestry | 3 |
| 4 | Agent tools | Turn each agreed definition (at risk of cancellation, missed SLA, dirty node, healthy full sync, race condition, allocation conflict) into an exact rule with fields and thresholds | AI Engineer 1 | All 6 rules signed off by Tapestry | 2 |
| 5 | Guardrails | Agree with Tapestry's security team what customer data may be sent to the model | AI Architect, AI Engineer 2 | Written agreement from Tapestry's security team | 1 |
| 6 | Evals | Collect 30+ real questions from ops and customer-service users, each with its correct answer, to start the accuracy test set | AI Engineer 2 | 30+ questions with correct answers received | 1 |
| 7 | Observability | Set up AgentCore Observability so agent traces are recorded inside Tapestry's AWS account | AI Architect, AI Engineer 1 | A sample trace is recorded in Tapestry's account | 1 |
| | **Total** | | | | **10** |

### Sprint 1 (Weeks 2–4): Capacity and audit trail

Chat widget inside the OMS dashboard, connected to the OMS

Store and DC Capacity
- Current capacity utilization across all DCs
- Stores at risk of running out of capacity based on order volume
- Daily capacity snapshots start (for the Sprint 4 trend)

Compliance & Audit Trail
- All modifications made to order #X and by whom
- All manual interventions on an order
- Price overrides done by associates
- Audit report for orders in a date range

#### Prerequisites

| # | Prerequisite | Blocks |
|---|---|---|
| 1 | Read-replica API access and sample data | Agent tools |
| 2 | AWS Bedrock access (account, region, 2–3 approved models) and hosting approval from IT and security | Agent core, Performance |
| 3 | API access to capacity data, and the agreed capacity formulas | Agent tools |
| 4 | APIs that support totals across many records, or an aggregation layer | Agent tools |
| 5 | How the OMS dashboard embeds the widget and passes the user's identity and role to the agent | Sprint 1 demo |
| 6 | Agreement on what customer data may be sent to the model | Guardrails |
| 7 | 30+ real questions with correct answers | Evals |
| 8 | Agreed turnaround from Tapestry for new API endpoints when gaps are found | Agent tools |

#### AI tasks

| # | Workstream | Tasks | Owner | Keeping Track | Effort (days) |
|---|---|---|---|---|---|
| 1 | Agent core | Set up the agent on AWS Bedrock with a default model and a router. Clear tool descriptions let it pick the right tool, and it replies politely to questions later sprints will cover | AI Architect, AI Engineer 1 | Right tool chosen on the test set; later-sprint questions get a polite reply | 4 |
| 2 | Agent core | Pull the key details out of each question: order number, date range, store or DC, user | AI Engineer 1 | Details picked out correctly on the test set, including reworded questions | 2 |
| 3 | Agent tools | Build the order timeline: one clean view of everything that happened to an order | AI Engineer 1, Data Engineer | Timeline for sample orders matches what Sterling shows | 3 |
| 4 | Agent tools | Build **one audit tool** with filters for order, date range, change type and user. Covers: all changes to an order and who made them; manual interventions; price overrides by associates; audit report for a date range | AI Engineer 2 | All 4 audit questions answered correctly on the test set | 4 |
| 5 | Agent tools | Build **one capacity tool** for stores and DCs, using the formulas agreed with Tapestry and returning results the chat widget can turn into charts. Covers: current DC utilization; stores at risk of running out of capacity | AI Engineer 2, Data Engineer | Results match Tapestry's formulas for sample stores and DCs; charts show in the demo | 4 |
| 6 | Guardrails | Make every answer show the data it's based on, and never guess | AI Engineer 1 | Every test-set answer shows its data; no made-up values | 2 |
| 7 | Guardrails | Add guardrails: read-only access, clear "not found" messages, limits on very large date ranges, no customer data in logs | AI Architect, AI Engineer 2 | Each guardrail has a passing test; log check finds no customer data | 2 |
| 8 | Evals | Build an accuracy test set of about 30 real questions with correct answers, including different wordings of the same question. Run it on every change | AI Engineer 2 | Test set runs on every change; accuracy shown at the Sprint 1 demo | 3 |
| 9 | Observability | Set up tracing, so we can see every step the agent took to reach an answer | AI Engineer 1 | Every test-set question has a full trace | 2 |
| 10 | Performance | Use the test set to compare 2–3 Bedrock models that Tapestry has approved (for example, Claude Sonnet and Claude Haiku). Measure correct tool and filter choice, response time and cost per question, then pick the best balance and record why | AI Architect, AI Engineer 1 | Model chosen, with accuracy, response time and cost per question recorded | 2 |
| 11 | Performance | Measure response time and cost for every test-set question from the traces, and record them as the baseline | AI Engineer 1 | Baseline recorded for each question type | 1 |
| | **Total** | | | | **29** |

### Sprint 2 (Weeks 5–7): Cancellation, backorder, RCA part 1

Cancellation Analysis
- Orders above $500 at risk of cancelling
- Cancellations by order capture time and race conditions

Backorder Analysis
- Why was order #WCPXXXX not allocated inventory
- How many orders are at risk of cancellation in the next X hours
- Items with allocation conflicts across multiple orders

Root Cause Analysis, part 1
- Trace back why order #X is stuck or delayed
- What is causing the increase in backorder count today; were the morning full syncs healthy

#### Prerequisites

| # | Prerequisite | Blocks |
|---|---|---|
| 1 | Signed-off rules for at risk of cancellation, race condition, allocation conflict and healthy full sync | Agent tools, Agent workflows |
| 2 | API access for order details, order search, inventory (supply, demand, reservations, safety stock) and full-sync records | Agent tools |
| 3 | Past incidents already solved by ops experts, with their causes | Agent workflows, Evals |
| 4 | Ops experts checking investigation answers each week | Agent workflows |

#### AI tasks

| # | Workstream | Tasks | Owner | Keeping Track | Effort (days) |
|---|---|---|---|---|---|
| 1 | Agent core | Add the Sprint 2 question types to the router | AI Engineer 1 | Sprint 2 questions go to the right tool on the test set | 1 |
| 2 | Agent core | Add conversation memory, so users can ask follow-ups like "what about order Y?" or "only for DC 5" | AI Architect, AI Engineer 1 | Follow-up questions answered correctly in multi-turn tests | 3 |
| 3 | Agent tools | Build **one order details tool** that returns an order's lines, status, holds, promised dates, allocation status and value | AI Engineer 2 | Details for sample orders match Sterling | 2 |
| 4 | Agent tools | Build **one order search tool** with filters for status, value, promised date, capture time, item and node. Covers: orders above $500 at risk of cancelling; orders at risk of cancellation in the next X hours; cancellations by order capture time and race conditions | AI Engineer 2 | All 3 covered questions answered correctly on the test set | 4 |
| 5 | Agent tools | Build **one inventory tool** that returns supply, demand, reservations and safety stock by item and node. Covers: items with allocation conflicts across multiple orders | AI Engineer 2 | Numbers for sample items and nodes match Sterling | 3 |
| 6 | Agent tools | Build **one inventory sync tool** that returns each full sync's start time, end time, record count and errors | AI Engineer 2 | Sync details match Sterling's sync records | 1 |
| 7 | Agent tools | Code the agreed rules (at risk of cancellation, race condition, allocation conflict, healthy full sync) into the tools, so every answer uses the same definition | AI Engineer 1 | Each rule gives the same result as Tapestry's worked examples | 2 |
| 8 | Agent workflows | Investigation: why order #X is stuck or delayed (holds, then allocation, then release, then shipment) | AI Architect, AI Engineer 1 | Reaches the same cause as ops experts on past incidents | 3 |
| 9 | Agent workflows | Investigation: why order #WCPXXXX was not allocated inventory (stock at each node, then safety stock, then reservations by other orders) | AI Engineer 1 | Reaches the same cause as ops experts on past incidents | 3 |
| 10 | Agent workflows | Investigation: why backorders rose today (compare with a normal day, split by item and node, then check whether the morning full syncs were healthy) | AI Engineer 1, AI Engineer 2 | Reaches the same cause as ops experts on past incidents | 3 |
| 11 | Agent workflows | Show investigation answers as the conclusion first, then the evidence from each step checked | AI Engineer 1 | Every investigation answer leads with the conclusion and shows each step's evidence | 1 |
| 12 | Guardrails | Add Amazon Bedrock Guardrails to block prompt attacks and off-topic requests | AI Architect, AI Engineer 2 | Prompt-attack and off-topic test questions are blocked | 1 |
| 13 | Evals | Add the Sprint 2 questions to the test set, plus past incidents that ops experts have already solved | AI Engineer 2 | Sprint 2 questions and past incidents in the test set; accuracy shown at the Sprint 2 demo | 2 |
| 14 | Observability | Trace every investigation step by step, so we can see which check led to the conclusion and where a wrong answer went wrong | AI Architect, AI Engineer 1 | Every investigation answer has a step-by-step trace | 1 |
| 15 | Performance | Give each investigation a maximum number of steps and a time limit, so it stops and reports what it found so far | AI Architect, AI Engineer 1 | No investigation runs past its limit; partial findings are reported | 1 |
| | **Total** | | | | **31** |

### Sprint 3 (Weeks 8–10): Customers, payments, RCA part 2, cancellation and backorder recommendations

Customer Order History
- Complete order journey for a customer email or phone
- Previous cancellations or returns for this customer
- Average order value and order frequency
- Customers with multiple failed payment attempts

Payments & Reconciliation
- Total value of orders pending payment capture
- Orders with partial refunds and their reasons
- Potential fraud: gift-card orders created then cancelled to generate new GCs on the same billing details

Root Cause Analysis, part 2
- Why are eCOMM / Aptos / SOM / COM orders slower

Cancellation Analysis
- Recommend inventory transfers to optimize fulfilment

Backorder Analysis
- Dirty node and safety-stock clean-up recommendations

#### Prerequisites

| # | Prerequisite | Blocks |
|---|---|---|
| 1 | ESB drop time for each order in Sterling's data (field confirmed in Sprint 0) | Agent tools |
| 2 | Billing details for matching, and agreed gift-card matching rules | Agent workflows |
| 3 | Fraud cases with known outcomes | Evals |
| 4 | API access for customers and payments | Agent tools |
| 5 | If masking is required: user roles defined, and masking rules for each role | Guardrails |
| 6 | Ops experts reviewing recommendations each week | Agent workflows, Evals |
| 7 | Signed-off dirty node rule | Agent workflows |

#### AI tasks

| # | Workstream | Tasks | Owner | Keeping Track | Effort (days) |
|---|---|---|---|---|---|
| 1 | Agent core | Add the Sprint 3 question types to the router | AI Engineer 1 | Sprint 3 questions go to the right tool on the test set | 1 |
| 2 | Agent tools | Build **one customer tool** that finds a customer by email or phone, whatever the format, and returns their orders. Covers: complete order journey; previous cancellations or returns; average order value and order frequency | AI Engineer 2 | Customers found across email and phone formats; all 3 covered questions correct on the test set | 3 |
| 3 | Agent tools | Build **one payment tool** with filters for order, customer, payment status, payment type and date range. Covers: customers with multiple failed payment attempts; total value pending payment capture; partial refunds and their reasons | AI Engineer 2 | All 3 covered questions answered correctly on the test set | 3 |
| 4 | Agent tools | Build **one order timing tool** that compares the ESB drop time with the OMS create and release times, by channel. Covers: why eCOMM / Aptos / SOM / COM orders are slower | AI Engineer 2, Data Engineer | Times for sample orders match Sterling's records | 3 |
| 5 | Agent workflows | Build the gift-card fraud check: gift-card orders created then cancelled, where new gift cards went to the same billing details, using matching rules agreed with Tapestry. Results are flagged for review, not reported as proven fraud | AI Engineer 1 | Known fraud cases are flagged; every result is labelled "for review" | 4 |
| 6 | Agent workflows | Recommendation: inventory transfers. For orders at risk of cancelling, find nodes with spare stock and suggest transfers | AI Engineer 1 | Ops experts agree with the sample they review each week | 3 |
| 7 | Agent workflows | Recommendation: dirty nodes and safety stock. Find nodes with repeated allocation failures or stock that doesn't match, and suggest clean-up | AI Engineer 1 | Ops experts agree with the sample they review each week | 3 |
| 8 | Agent workflows | Show each recommendation with its reason, the evidence and the orders it would help. Recommendations are advice only; the agent never changes OMS data | AI Engineer 1 | Every recommendation shows reason, evidence and affected orders; the agent has no write access | 1 |
| 9 | Guardrails | If required by Tapestry, mask customer data in answers based on the user's role, following the rules agreed in Sprint 0 | AI Architect, AI Engineer 2 | Masking tests pass for every role | 2 |
| 10 | Evals | Add the Sprint 3 questions and fraud cases with known outcomes to the test set, and set up the weekly expert review of recommendations | AI Engineer 2 | Test set updated; expert review held every week | 3 |
| 11 | Observability | Capture user feedback (thumbs up / down and a comment) on every answer, linked to its trace | AI Engineer 1, Full Stack Engineer | Feedback recorded and reviewed every week | 1 |
| 12 | Performance | Speed up investigations: run independent checks in parallel, show progress while the agent works, and send the model only the fields it needs. Showing progress needs the widget to support streamed updates | AI Engineer 1, Full Stack Engineer | Investigation response time improves against the baseline | 2 |
| 13 | Performance | Add caching: Bedrock prompt caching for the fixed instructions and tool descriptions, and caching of slow-changing reference data (stores, nodes, items). Answers on live orders are never cached | AI Architect, AI Engineer 2, Data Engineer | Response time and cost per question drop | 2 |
| | **Total** | | | | **31** |

### Sprint 4 (Weeks 11–13): Comparisons and open questions

Comparative Analysis
- Today's order metrics vs same day last week / month / year
- How fulfilment performance differs across warehouses
- Brand and channel comparisons

Store and DC Capacity
- Capacity snapshots and trend over time

Natural Language Querying
- Orders above $500 at risk of cancelling
- Promised for today but not yet shipped (missed SLAs)
- Customers who ordered product X but received Y
- Complex ranges: Black Friday to Cyber Monday promo categories

#### Prerequisites

| # | Prerequisite | Blocks |
|---|---|---|
| 1 | Tapestry's fiscal calendar and the dates of named promo periods for each year | Agent tools |
| 2 | One year of order history on the read replica | Agent tools |
| 3 | A query endpoint or read-only database access, and the list of tables we may use | Text-to-SQL |
| 4 | Signed-off missed-SLA rule | Agent tools |
| 5 | 20+ open-ended questions with correct answers | Evals |

#### AI tasks

| # | Workstream | Tasks | Owner | Keeping Track | Effort (days) |
|---|---|---|---|---|---|
| 1 | Agent core | Add the Sprint 4 question types to the router. Known tools are always tried first; text-to-SQL is used only when no tool fits | AI Engineer 1 | Questions a tool covers never go to text-to-SQL on the test set | 1 |
| 2 | Agent tools | Build the business calendar: same day last week, month and year on Tapestry's fiscal calendar, and named periods like Black Friday to Cyber Monday for each year | Data Engineer, AI Engineer 1 | Dates match Tapestry's fiscal calendar for sample days and named periods | 3 |
| 3 | Agent tools | Build **one metrics tool** that returns order count, value, units, cancellations and shipping time for any period, split by warehouse, brand, channel or product category, with a two-period comparison and chartable results. Covers: today vs same day last week / month / year; fulfilment by warehouse; brand and channel comparisons; Black Friday to Cyber Monday promo categories | AI Engineer 1, Data Engineer | All 4 covered questions answered correctly on the test set; charts show in the demo | 5 |
| 4 | Agent tools | Extend the capacity tool to read the daily snapshots. Covers: capacity snapshots and trend over time | AI Engineer 2 | Trend matches the stored daily snapshots | 1 |
| 5 | Agent tools | Add the agreed missed-SLA rule to the order search tool. Covers: promised for today but not yet shipped | AI Engineer 2 | Missed-SLA list matches Tapestry's own check for sample days | 1 |
| 6 | Agent workflows | If the APIs don't allow queries, answer open questions by combining the existing tools, and tell the user clearly when a question can't be answered | AI Engineer 1 | Every open question gets an answer or a clear "can't answer" | 3 |
| 7 | Text-to-SQL | Build text-to-SQL for questions no tool covers, such as "Customers who ordered product X but received Y". The model only sees an approved list of tables with plain-English descriptions, and the query is shown with the answer | AI Architect, AI Engineer 2 | Query shown with every answer; open questions in the test set answered correctly | 3 |
| 8 | Text-to-SQL | Build a library of checked question-and-query examples that guide text-to-SQL towards correct queries | AI Engineer 2 | Accuracy on open questions improves with the library | 3 |
| 9 | Guardrails | Check every generated query before it runs: read-only, approved tables only, row limit and time limit | AI Architect, AI Engineer 2 | No unsafe query ever runs | 2 |
| 10 | Evals | Add the Sprint 4 questions, 20+ open questions and unsafe query attempts (deletes, updates, very large queries) to the test set | AI Engineer 2 | All unsafe query attempts are blocked | 2 |
| 11 | Evals | Run the full test set across all sprints, record the accuracy for each client question, and list the gaps to fix in hardening week | AI Engineer 2 | Accuracy recorded for all 30 client questions; gap list ready for week 14 | 2 |
| 12 | Observability | Extend tracing to text-to-SQL (every generated query, and whether the checks passed or blocked it), and build an observability dashboard: questions asked, accuracy, errors, response time and cost per question | AI Architect, AI Engineer 1 | Dashboard reviewed at the Sprint 4 demo | 2 |
| 13 | Performance | Model routing: a faster, cheaper model for simple lookups and a stronger one for investigations and text-to-SQL | AI Architect, AI Engineer 1 | Response time and cost per lookup drop against the baseline | 2 |
| | **Total** | | | | **30** |

### Week 14: Hardening

Fix what the accuracy tests found, plus guardrails, access control and speed. Load test with the expected number of users at the same time, and fix the slowest questions. Accuracy tests run every sprint from week 2, so this week is for fixing, not discovering.

### Week 15: UAT prep

Test scripts, user accounts, a stable environment, training and a known-issues list. Tapestry names the UAT testers before this week starts.

### Week 16: UAT

## Team impact of the client's order

- **Data Engineer:** totals across many records are needed in Sprint 1 for capacity, not Sprint 2. This is the biggest change.
- **Full Stack:** charts are needed in Sprint 1 for the capacity demo.

## Notes on the plan

- **The capacity trend and comparisons sit in Sprint 4 on purpose.** Both need history to build up. The Data Engineer starts daily capacity snapshots in Sprint 1.
- **"Same day last year" needs one year of data on the replica.** Confirm in Sprint 0.
- **No spare week.** A slip in Sprint 4 eats into hardening.

## Talking points for the client

- **We follow your sprint order,** with three small changes (see "Client's suggested sprint order").
- **Recommendations come one sprint after the investigations,** so they are built on verified answers.
- **The capacity trend comes in Sprint 4,** because it needs history to build up. Current utilization and stores at risk are still in Sprint 1.
- **UAT moves from week 13 to week 16.** Four build sprints end in week 13, and hardening and UAT prep need weeks 14 and 15.
- **What they get:** a demo every 3 weeks (weeks 4, 7, 10, 13), so they see progress and can change priorities along the way.
- **The fallback if the UAT date can't move:** keep UAT in week 13 and move Sprint 4's questions to a phase 2.

## Risks

| Risk | Impact | Mitigation |
|---|---|---|
| APIs only support single-record lookups, not totals | Capacity (Sprint 1), comparisons and open questions are at risk | Check in Sprint 0; build an aggregation layer, or ask Tapestry for a reporting endpoint |
| Capacity data isn't available through the APIs by week 2 | Sprint 1 demo is half empty | Confirm in Sprint 0; swap capacity with customer order history if needed |
| The ESB drop time isn't in Sterling's data | "Why are orders slower" is blocked | Confirm the field in Sprint 0 when mapping questions to APIs; start capacity snapshots early |
| The OMS dashboard can't embed the widget or pass the user's role, or its team is slow to help | Sprint 1 demo and role-based access at risk | Name a dashboard contact and agree the embedding approach in Sprint 0 |
| Sprint 2 holds three investigations | Sprint 2 slips | AI Engineer 2 supports AI Engineer 1; recommendations already moved to Sprint 3 |
| Business definitions not agreed | Inconsistent answers | Signed-off definitions are a Sprint 0 exit criterion |
| Wrong answers reduce user trust | Low adoption | Accuracy tests every sprint; every answer shows its data and query |
| Customer data exposure | Compliance issue | Agreement on what customer data the model may see, no customer data in logs, role-based access, full audit log, and masking if required |
| Slow APIs for large queries | Poor user experience | Caching, aggregation layer |
| Bedrock usage limits (quotas) slow down or reject requests when many users ask at once | Slow or failed answers in UAT and after launch | Load test in week 14 |

## Open questions

1. **UAT date:** has the client accepted UAT in week 16? Their order has four build sprints ending in week 13.
2. **API shape:** fixed endpoints (like `getOrderDetails`), or a query/reporting endpoint that supports totals and filters?
3. **Capacity history:** does the replica hold it? Capacity data itself is in Sterling (decided). If not, our daily snapshots start in Sprint 1.
4. **Who builds the APIs,** and can we request new endpoints? How fast?
5. **Hosting:** the LLM is AWS Bedrock, and the agent runs on AgentCore Runtime inside Tapestry's AWS account (decided). Still open: hosting approval from IT and security, and which Bedrock models and region are approved.
6. **Chat channel:** answered. A chat widget inside the OMS dashboard.
7. **Users:** more detail on the ops analyst and customer-service roles is still to come.
8. **History:** how much history does the replica hold?
9. **Accuracy target for UAT:** set after the API capabilities are known.
10. **How the assistant is used:** during live customer calls, or for analysis at a desk? This shapes how fast answers need to be.
11. **OMS dashboard:** who owns it, how is the widget embedded, and how does the dashboard pass the user's identity and role to the agent?
12. **Network path:** how do the tool Lambdas reach the Sterling APIs (private link, VPN or an allow-listed endpoint)? Owner: Tapestry IT. Needed by Sprint 0.
13. **Sterling reference documents** (schema design, table details, glossary): where do they live, and may they go in git? They are Tapestry's documents. Owners: Tapestry, AI Architect. Needed by Sprint 0.
14. **Widget code:** is it in this repo (`frontend/`) or in the dashboard team's repo? Owners: Tapestry dashboard team, Full Stack Engineer. Needed by Sprint 0.
15. **Infrastructure tooling:** Terraform or CDK for `infra/`? Owner: AI Architect. Needed by Sprint 0.
16. **Where the Data Engineer's pieces live** (aggregation layer, metric definitions, business calendar): flat modules in `bot/` until there are more than three or four. Owners: AI Architect, Data Engineer. Needed by Sprint 1.
17. **One `sterling.py`, or a `bot/sterling/` package?** One file until it passes about 300 lines. Owner: AI Architect. Needed by Sprint 1.
18. **Business rules** (at risk of cancellation, missed SLA, ...): inside each tool, or one shared `bot/rules.py` so each rule has one definition? Owner: AI Architect. Needed by Sprint 1.
