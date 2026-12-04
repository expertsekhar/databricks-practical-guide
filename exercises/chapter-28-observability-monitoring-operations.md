# Chapter 28 Exercises — Observability, Monitoring and Operational Excellence

Use the GlobalMart lakehouse scenario. Apply all queries in a non-production workspace and adapt system-table names and schemas to the cloud and region in use.

## Exercise 1 — Observability inventory

Create an inventory for one critical data product. Identify its jobs, pipeline, source tables, Gold outputs, dashboards, model endpoints, owners and downstream consumers.

**Deliverable:** a service map with telemetry sources and access owners.

## Exercise 2 — Job reliability

Using `system.lakeflow.job_run_timeline`, calculate daily run counts, success rate, failure count and p95 duration for the last 30 days. Aggregate time-sliced records to run level before calculating metrics.

**Questions**
1. Which job has the highest failure rate?
2. Is its duration increasing?
3. How would you distinguish a job that never triggered from one that started and failed?

## Exercise 3 — Query performance regression

Use `system.query.history` to identify slow or failed SQL statements for a dashboard workload. Compare duration and status over two time windows.

**Deliverable:** a short root-cause hypothesis and the additional evidence needed from Query History UI, query profile and Spark UI.

## Exercise 4 — Pipeline quality monitoring

Inspect the Lakeflow pipeline event log. Identify update outcomes, expectation failures, row counts and progress events. If the regional `pipeline_events` system table is unavailable, use the individual pipeline event log.

**Deliverable:** a dashboard specification for pipeline health and data-quality trends.

## Exercise 5 — Freshness SLO

Define freshness SLIs for GlobalMart Sales, Customer and Inventory products. Set a target, measurement window, business calendar, alert severity and owner for each.

**Challenge:** explain why “pipeline succeeded” does not prove “data is fresh and correct.”

## Exercise 6 — Spark incident diagnosis

Create a skewed join workload and inspect the physical plan, task-duration distribution, shuffle metrics and spill. Propose two remediations and describe how you would validate that they improve end-to-end performance.

## Exercise 7 — Incident response simulation

Scenario: the daily Sales Gold table is stale, a dashboard is showing yesterday's totals and the upstream job reports success.

Produce:
- Incident severity and customer-impact statement.
- Evidence collection checklist.
- Containment and recovery plan.
- Data reconciliation and business validation criteria.
- Blameless postmortem with root cause, contributing factors and tracked actions.

## Exercise 8 — Alert quality

Design alerts for job failure, freshness breach, pipeline expectation failure, query latency and inference errors. For each alert specify a threshold, evaluation window, severity, owner, deduplication key, runbook and recovery condition.

Avoid paging on a single transient event unless the business impact justifies it.

## Review questions

1. What is the difference between metrics, logs, traces and events?
2. Why should time-sliced job timeline rows be aggregated to run level?
3. What are the limitations of system tables as a real-time alerting mechanism?
4. How do SLIs, SLOs and error budgets influence operational decisions?
5. Why must monitoring include data quality and freshness, not only infrastructure health?
6. What sensitive information should never be written to application logs?
7. What makes an incident postmortem blameless and useful?

## Suggested solutions

- **Exercise 2:** group by workspace and run ID; use minimum start and maximum end; calculate the outcome at run level. Confirm current schema before using exact fields.
- **Exercise 3:** segment query history by workload identity, statement type and time; then inspect query profiles and Spark UI for scan, shuffle, skew and spill evidence.
- **Exercise 4:** classify event types and parse documented fields only; aggregate expectation outcomes by pipeline, flow/table and update window.
- **Exercise 5:** measure the age of the latest accepted business event, not merely the last successful job completion timestamp.
- **Exercise 6:** test broadcast where safe, improve partitioning, address skew, reduce unnecessary shuffles and compare equivalent input volumes.
- **Exercise 7:** stop downstream publication if correctness is uncertain; validate source completeness and idempotency before replay.
- **Exercise 8:** alert on sustained or business-impacting conditions; route to an accountable owner and include a tested runbook.
