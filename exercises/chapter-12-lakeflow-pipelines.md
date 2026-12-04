# Chapter 12 Exercises — Lakeflow Declarative Pipelines

Use the GlobalMart order-event scenario. Implement exercises in a development workspace and deploy definitions through Lakeflow Declarative Pipelines or supported deployment tooling.

## Exercise 1 — Model a declarative dependency graph

Design a pipeline with Bronze order events, Silver validated orders, Silver customer enrichment, Gold daily store sales and Gold customer purchase metrics.

1. Draw the dependency graph.
2. Identify streaming tables versus materialized views.
3. Explain which transformations are append-oriented and which require recomputation or incremental maintenance.
4. Define dataset ownership and target schemas.

**Expected outcome:** pipeline graph and dataset design record.

## Exercise 2 — Build a streaming table

1. Read the Chapter 11 Auto Loader Bronze table as a stream.
2. Create a Silver streaming table.
3. Standardise store identifiers and derive event date.
4. Confirm the pipeline dependency graph.
5. Add source files and observe incremental processing.

**Expected outcome:** Bronze-to-Silver streaming table.

## Exercise 3 — Build a materialized view

Create a Gold daily store sales view. Aggregate amount and distinct orders by store and date, reconcile against batch SQL, inspect refresh behaviour and determine whether the query is incrementally maintained or requires full refresh in your environment.

**Expected outcome:** reconciled Gold materialized view and performance note.

## Exercise 4 — Implement data quality expectations

Define rules for required event/order identifiers, valid timestamps, non-negative amounts, supported currencies and valid store identifiers. For each rule, select observe, drop or fail semantics and justify the choice.

**Expected outcome:** quality contract with rule owner, severity, action and response procedure.

## Exercise 5 — Design quarantine

Create a quarantine dataset using the same deterministic predicates as Silver. Add rejection reason, source file and ingestion timestamp. Verify invalid rows are retained and define a review/reprocessing process that avoids duplicates during retries.

**Expected outcome:** tested quarantine flow and runbook.

## Exercise 6 — Pipeline deployment environments

Create development and production configurations. Parameterise catalog, schema and source volume; configure a least-privilege pipeline identity; define approval and rollback; and document secret and storage-permission management.

**Expected outcome:** deployment configuration and access-control matrix.

## Exercise 7 — Monitor pipeline updates

Inspect update details and event logs. Identify dataset progress and failures, review expectation metrics and lineage, define alerts for failures/freshness/quality thresholds, and assign owners.

**Expected outcome:** monitoring specification and alert runbook.

## Exercise 8 — Recovery and schema change

Introduce an optional source field, observe schema evolution, test malformed records and type mismatch, recover from a failed update, and reconcile downstream compatibility and record counts.

**Expected outcome:** schema-change and recovery test evidence.

## Review questions

1. What is the difference between a streaming table and a materialized view?
2. How does a declarative pipeline determine execution order?
3. What is the purpose of an expectation?
4. When should a rule drop a row rather than fail an update?
5. Why is quarantine useful?
6. Why might a materialized view require a full refresh?
7. What can the pipeline event log provide?
8. Why separate production pipeline identity from developer access?

## Suggested solution principles

- Express dependencies through dataset references, not imperative notebook sequencing.
- Use streaming tables for suitable incremental workloads and materialized views for maintained query results.
- Choose expectation actions according to business severity and recovery requirements.
- Preserve invalid records in a governed quarantine path when investigation is needed.
- Validate incremental refresh support rather than assuming every query is incremental.
- Use environment-specific deployment configuration and least-privilege identities.
- Monitor quality, freshness, lineage, cost and business reconciliation together.
