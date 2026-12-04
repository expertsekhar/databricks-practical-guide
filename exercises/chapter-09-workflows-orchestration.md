# Chapter 9 Exercises — Workflows, Jobs and Orchestration

Use the GlobalMart case study. Where workspace access is unavailable, complete the design and configuration exercises using the sample job settings in the chapter notebooks.

## Exercise 1 — Draw the dependency DAG

Design a daily workflow with these tasks:

- Ingest customers, products and orders.
- Validate and standardise each source.
- Publish daily sales and customer aggregates.
- Run data quality checks.
- Send a success notification.

**Tasks**
1. Identify tasks that can execute in parallel.
2. Draw the dependency DAG.
3. Explain which task should be the final quality gate.
4. Identify one dependency that should not be represented as a simple time delay.

**Expected outcome:** a DAG with explicit data dependencies and a short explanation of parallelism.

## Exercise 2 — Configure a multi-task Job

Adapt the Jobs API-style settings example.

**Tasks**
1. Replace all workspace notebook paths.
2. Select an approved runtime and compute policy.
3. Set a maximum of one concurrent run.
4. Add bounded retries to ingestion and transformation tasks.
5. Set a longer timeout for Gold publishing.
6. Keep the schedule paused until a manual validation run succeeds.

**Expected outcome:** a reviewed job definition or a screenshot/export of the configured workflow. Do not commit secrets.

## Exercise 3 — Parameterise a backfill

The business team requests a replay for a specific date.

**Tasks**
1. Add a validated `run_date` parameter.
2. Add an environment parameter with allowed values `dev`, `test` and `prod`.
3. Explain how the same code can be promoted without hard-coded catalog names.
4. Describe how to avoid a replay duplicating existing business records.

**Expected outcome:** parameter validation code and a concise replay strategy.

## Exercise 4 — Retry policy workshop

Classify each failure and decide whether to retry:

| Failure | Retry? | Reason / remediation |
|---|---|---|
| Temporary object-storage timeout |  |  |
| Missing required source column |  |  |
| Permission denied on target schema |  |  |
| Driver lost after a successful MERGE |  |  |
| Invalid date parameter |  |  |

**Expected outcome:** a bounded retry policy with an idempotency explanation for each retriable task.

## Exercise 5 — Implement a quality gate

Implement checks for:

- Target table exists.
- Required columns exist.
- At least one row exists for the business date.
- Business keys are non-null.
- Duplicate business keys are absent.

**Expected outcome:** a quality-gate notebook that fails the task with an actionable error when a contract is violated.

## Exercise 6 — Task values and notifications

**Tasks**
1. Publish the business date, batch identifier and output row count as task values.
2. Read the values in a downstream notification task.
3. Design a failure notification containing the job run URL, failed task and business impact.
4. Ensure notification text contains no credentials or sensitive row-level information.

**Expected outcome:** task-value producer/consumer examples and a notification template.

## Exercise 7 — Production readiness review

Review a proposed workflow and score it against:

- Explicit dependencies.
- Parameter validation.
- Idempotency and restartability.
- Retry and timeout policy.
- Concurrency protection.
- Compute cost and runtime.
- Alert ownership.
- Monitoring and audit retention.
- CI/CD and rollback.

**Expected outcome:** a one-page production readiness assessment with owners and remediation actions.

## Exercise 8 — Failure injection lab

In a non-production workspace:

1. Cause a controlled task failure before writing.
2. Cause a controlled failure after an idempotent write but before task completion.
3. Observe retry behaviour and task output.
4. Verify that the second run does not duplicate records.
5. Restore the task and confirm the quality gate passes.

**Expected outcome:** evidence that the workflow can recover safely from partial failure.

## Review questions

1. What does a task dependency guarantee, and what does it not guarantee?
2. Why are retries unsafe for a non-idempotent append?
3. When should a task publish a task value rather than write a table?
4. Why is a quality gate separate from the Gold transformation?
5. What is the operational risk of allowing overlapping runs?
6. Why should a production schedule remain paused until a manual run is validated?

## Suggested solutions

- Parallelise independent source ingestion and independent domain checks, but make Silver depend on the relevant Bronze outputs.
- Use bounded retries for transient infrastructure failures; fail fast on deterministic data, schema and permission errors.
- Make reruns deterministic using stable keys, MERGE or replace-by-partition semantics and durable checkpoints.
- Publish only small run metadata as task values; persist important audit history in governed storage.
- Notify consumers only after the quality gate has passed.
