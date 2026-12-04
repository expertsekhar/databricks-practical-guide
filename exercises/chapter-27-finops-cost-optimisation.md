# Chapter 27 Exercises — Databricks FinOps, Cost Optimisation and Capacity Management

## Exercise 1 — Build a billing intelligence view
Use `system.billing.usage` to build a daily dataset containing usage date, workspace, SKU, product, usage unit, cost centre, owner and environment.

1. Inspect the table schema and identify which metadata fields are populated for each workload type.
2. Group usage by product, SKU and workspace for the previous 30 days.
3. Quantify tagged versus unallocated usage.
4. Identify the five largest workload contributors.
5. Document system-table permissions, retention and expected data latency.

**Deliverable:** SQL view, dashboard mock-up and data dictionary.

## Exercise 2 — Design a tag and allocation standard
Define mandatory tags for a multi-team GlobalMart environment.

Your standard must cover:
- business unit and cost centre;
- product and project;
- environment;
- workload/service name;
- accountable owner;
- optional data classification or criticality where appropriate.

Explain how you will enforce tags on classic compute and attribute serverless usage using supported usage policies. Describe how missing tags will be reported and remediated.

## Exercise 3 — Build a contract-aware cost estimate
Join usage records to the effective list-price record for each SKU and usage interval.

1. Inspect the current `system.billing.list_prices` schema.
2. Identify the correct join keys, price-effective interval, currency and usage unit.
3. Calculate estimated list-price cost at the usage-record grain before aggregation.
4. Explain how discounts, negotiated rates, commitments, taxes, cloud infrastructure and currency conversion affect the final invoice.
5. Document how correction records are handled.

**Deliverable:** query, assumptions and reconciliation checklist.

## Exercise 4 — Right-size a daily ETL workload
GlobalMart processes two million order records daily. Three compute configurations have different DBU consumption, runtime and success rates.

1. Compare DBUs and total estimated cost per million records.
2. Exclude failed runs from successful-output unit economics but report their failure cost separately.
3. Determine which configurations meet a 15-minute completion objective.
4. Propose one controlled benchmark to test your recommendation.
5. Explain why choosing the lowest DBU count may be misleading.

## Exercise 5 — SQL warehouse capacity review
Analyse query history and warehouse lifecycle events for a BI workload.

Identify:
- high-duration and high-frequency queries;
- peak concurrency and queueing;
- warehouse idle time;
- repeated or inefficient queries;
- periods of scale-up/scale-down;
- opportunities for query optimisation, caching, schedule changes or sizing changes.

Propose a configuration and define the latency/concurrency SLOs that must remain protected.

## Exercise 6 — Create a FinOps budget and forecast
For three GlobalMart cost centres, define monthly budgets, alert thresholds and accountable owners.

1. Calculate month-to-date utilisation and remaining budget.
2. Build a run-rate forecast.
3. Add project launches and seasonal assumptions.
4. Identify forecast confidence and risks.
5. Design escalation actions at warning and breach thresholds.

Explain why a budget alert should not be treated as a hard spend cap.

## Exercise 7 — AI workload unit economics
Design a scorecard for a RAG assistant and an agentic workflow.

Include:
- model and serving consumption;
- embedding and index-refresh cost;
- tokens and tool calls;
- cost per successful task;
- latency and reliability;
- answer quality/groundedness;
- cache hit rate and retry rate.

Propose controls that reduce cost without materially degrading quality or safety.

## Exercise 8 — FinOps operating model
Create a RACI matrix and monthly review agenda for platform engineering, workload owners, finance, business leaders and security.

Include:
- invoice reconciliation;
- cost attribution;
- budget/forecast variance;
- workload anomalies;
- optimisation experiments;
- realised savings;
- capacity and commercial decisions.

## Review prompts
- What is the difference between DBU consumption and total cloud cost?
- Why must tags be applied before usage occurs?
- Why can system-table usage differ from the final invoice?
- How do serverless and classic compute trade-offs differ?
- Why should cost per successful business outcome be preferred over raw DBU totals?
- Which guardrails prevent overspend without compromising production reliability?

## Suggested acceptance criteria
A strong implementation has validated usage queries, consistent workload attribution, a documented pricing model, repeatable workload benchmarks, measurable unit economics, budget owners, alert thresholds and a recurring FinOps review process.
