# Chapter 11 Exercises — Auto Loader and Advanced Ingestion

Use the GlobalMart scenario. The goal is to ingest multiple source feeds reliably while retaining enough evidence to diagnose schema drift and malformed records.

## Exercise 1 — Select an ingestion strategy

GlobalMart receives 50,000 small JSON files per day and 200 larger Parquet files per day.

1. Compare directory listing and file notification discovery.
2. Identify cloud-side components and permissions required for event-based discovery.
3. Decide whether feeds should share or separate ingestion jobs.
4. Explain how source file retention affects replay.

**Expected outcome:** an ingestion strategy with a short cost, latency and operational rationale.

## Exercise 2 — Build an Auto Loader Bronze pipeline

1. Create a governed landing path for order events.
2. Configure cloudFiles with the correct source format.
3. Define schema and schemaLocation.
4. Add source file and ingestion timestamp metadata.
5. Write to a Bronze Delta table.
6. Use a unique checkpoint location.
7. Run the ingestion again after adding new files.

**Expected outcome:** a repeatable incremental ingestion pipeline.

## Exercise 3 — Compare discovery modes

Implement directory listing mode in development. Then document the configuration and cloud prerequisites for file notification mode.

**Tasks**
- Compare discovery latency and cost.
- Identify event subscription, queue and permission dependencies.
- Define monitoring for missed or delayed notifications.
- Explain why file notification setup is not just a notebook option.

**Expected outcome:** a discovery-mode decision record.

## Exercise 4 — Handle schema evolution

The producer adds a nullable `promotion_code` field and changes `amount` formatting.

1. Test `addNewColumns`, `rescue` and `failOnNewColumns` behaviours where supported.
2. Configure a schema hint for amount.
3. Observe how a schema-change exception affects a running stream.
4. Verify how the stream is restarted.
5. Update downstream Silver validation.

**Expected outcome:** a schema evolution runbook and test evidence.

## Exercise 5 — Inspect rescued data

Create records with an unexpected field, an invalid timestamp and a malformed amount.

1. Configure a rescued-data column.
2. Inspect rescued payloads by source file.
3. Measure rescued-row percentage.
4. Decide which records can be accepted and which must be quarantined.
5. Define an owner and service-level objective for reviewing rescued data.

**Expected outcome:** rescued-data monitoring and a quarantine policy.

## Exercise 6 — Build a multi-feed framework

Use the framework notebook to register orders, customers and products.

1. Give each feed its own source, schema and checkpoint path.
2. Parameterise source system and target table.
3. Add feed-specific schema hints.
4. Create independent Workflow tasks.
5. Configure retries, timeouts and failure alerts.

**Expected outcome:** a reusable feed registry and an orchestration design.

## Exercise 7 — Replay and recovery drill

1. Run the stream and record its checkpoint.
2. Stop the stream and add new files.
3. Restart with the same checkpoint.
4. Verify that newly arrived files are processed.
5. In a non-production environment, test a controlled checkpoint reset and document the reprocessing impact.
6. Verify that the target is safe against duplicate business records.

**Expected outcome:** recovery and replay evidence.

## Exercise 8 — Production readiness review

Assess:
- Cloud storage permissions.
- Source and schema contracts.
- Discovery mode.
- Schema evolution and rescued data.
- Checkpoint lifecycle.
- File retention and archival.
- Throughput limits.
- Monitoring and alert ownership.
- Backfill and replay process.

**Expected outcome:** a signed-off production readiness checklist with owners and remediation dates.

## Review questions

1. What does Auto Loader track in its checkpoint?
2. Why is schemaLocation distinct from checkpointLocation?
3. What is the operational difference between directory listing and file notification modes?
4. Why can a stream stop when a new column is detected?
5. What kinds of data can be retained in rescued data?
6. Why should every source feed have its own checkpoint?
7. Why is a checkpoint reset a replay event?
8. Which responsibilities belong in Bronze and which belong in Silver?

## Suggested solution principles

- Select discovery mode based on scale, latency, cloud integration and operational ownership.
- Keep schema state, query checkpoint and source landing paths distinct.
- Explicitly choose schema evolution behaviour and test restart semantics.
- Monitor rescued data as a data-contract signal.
- Preserve source metadata and use quarantine for invalid business records.
- Make replay safe with deterministic ingestion, deduplication and idempotent downstream writes.
