# Chapter 9 — Databricks Workflows, Jobs and Orchestration

This chapter turns the GlobalMart lakehouse pipeline into a dependable, observable production workflow. It focuses on orchestration rather than reimplementing transformations from earlier chapters.

## Learning outcomes

By the end of this chapter, you will be able to:

- Model a multi-task Databricks Workflow as a dependency DAG.
- Select notebook, Python, SQL and condition tasks for appropriate work.
- Pass job parameters and task values safely.
- Configure retries, timeouts, concurrency limits and notifications.
- Choose job compute and schedule strategies.
- Design tasks to be restartable, idempotent and observable.
- Troubleshoot failed runs without confusing task retries with end-to-end transactions.

## GlobalMart scenario

The daily retail pipeline has four logical stages:

1. **Bronze ingestion** — land source-shaped customer, order and product data.
2. **Silver processing** — validate, standardise and deduplicate records.
3. **Gold publishing** — refresh business-facing sales and customer aggregates.
4. **Quality gate** — test freshness, row counts and business constraints before downstream consumers are notified.

The workflow is a DAG. Silver depends on Bronze; Gold depends on Silver; quality checks depend on Gold. Independent tasks can run in parallel when their data dependencies permit it.

## Repository contents

| File | Purpose |
|---|---|
| `01_workflows_and_multitask_jobs.py` | Workflow concepts, task DAG and a Jobs API settings example |
| `02_parameters_retries_and_notifications.py` | Parameters, task values, retry design, notifications and monitoring |
| `03_end_to_end_globalmart_orchestration.py` | End-to-end orchestration design and operational runbook |
| `../../exercises/chapter-09-workflows-orchestration.md` | Design and implementation exercises |
| `../../architecture/diagrams/chapter-09-workflow-dag.mmd` | GlobalMart workflow DAG |
| `../../architecture/diagrams/chapter-09-production-orchestration.mmd` | Production control and observability architecture |

## Before you begin

- Complete Chapters 1–8.
- Use a Databricks workspace with permission to create and run Jobs/Workflows.
- Import the repository notebooks into workspace paths, or replace the sample paths in the job definition with your own workspace notebook paths.
- Configure Unity Catalog, storage, secrets and compute according to your organisation's standards.
- Do not place personal access tokens, passwords or cloud credentials in notebooks or job JSON.

The notebook paths in the examples are illustrative workspace paths. A GitHub repository path is not automatically a workspace notebook path; import or sync the files first.

## Suggested execution order

1. Read the workflow design notebook.
2. Create a multi-task job in the Databricks Workflows UI using the task graph and settings example.
3. Run the parameter and reliability notebook to understand task parameters and values.
4. Adapt the end-to-end GlobalMart design to your workspace.
5. Complete the exercises and perform a deliberate failure/retry test in a non-production environment.

## Production design principles

- **Dependencies express data readiness.** Do not use task order as a substitute for explicit data dependencies.
- **Retries require idempotency.** A retry may rerun a task after partial side effects. Use deterministic keys, Delta MERGE patterns and durable checkpoints.
- **A workflow is not one distributed transaction.** Successful upstream tasks are not automatically rolled back when a downstream task fails.
- **Parameterise, do not fork.** Promote the same notebook or code artifact across environments using parameters and controlled configuration.
- **Observe every run.** Capture run identifiers, task outcomes, duration, input/output metrics and actionable failure messages.
- **Control concurrency.** Prevent overlapping runs from corrupting shared state or overwhelming source systems.

## Version and environment note

Databricks Jobs and Workflows capabilities, task types, compute choices and API fields can evolve. Treat the JSON in this chapter as an illustrative Jobs API 2.1-style configuration pattern; validate it against the API version and features enabled in your workspace before deployment. Serverless availability, notification destinations, system tables and permissions vary by cloud, region and account configuration.

The examples are instructional and have not been executed against a live Databricks workspace as part of this repository commit.
