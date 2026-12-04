# Chapter 06 — Medallion Architecture Exercises

## Exercise 1 — Layer responsibilities
1. Explain the purpose of Bronze, Silver, and Gold.
2. Identify which layer should preserve source-shaped records and ingestion metadata.
3. Define a data contract for each layer.
4. Explain why a medallion architecture is a logical pattern rather than a fixed number of physical databases.

## Exercise 2 — Bronze ingestion
1. Generate two batches of order records.
2. Append both batches to a Bronze Delta table.
3. Include source system, ingestion timestamp, and batch ID.
4. Demonstrate how a repeated business key is retained in Bronze.
5. Propose an idempotency key for retry-safe ingestion.

## Exercise 3 — Silver quality and deduplication
1. Cast source timestamps and amounts to appropriate types.
2. Define required-field, domain, and range checks.
3. Write invalid rows to a quarantine table with explicit error reasons.
4. Deduplicate records using a deterministic source sequence or event timestamp.
5. Reconcile Bronze input counts against valid, invalid, and duplicate counts.

## Exercise 4 — Gold data products
1. Define the grain of a daily sales aggregate.
2. Calculate order count, customer count, revenue, and average order value by date, region, and channel.
3. Explain which measures can safely be summed across dimensions.
4. Document the intended business consumers and refresh frequency.

## Exercise 5 — Slowly changing dimensions
1. Build a Type 1 dimension using MERGE.
2. Demonstrate that changed attributes overwrite the old values.
3. Build a Type 2 dimension with effective_from, effective_to, is_current, and an attribute hash.
4. Apply one changed customer and one new customer.
5. Validate that no business key has more than one current version.
6. Explain late-arriving changes and how effective-time corrections would be handled.

## Extension challenge — End-to-end GlobalMart pipeline
Build a repeatable Bronze-to-Silver-to-Gold pipeline with:
- Batch identifiers and source lineage.
- Explicit schema and data quality checks.
- Quarantine for invalid records.
- Deterministic deduplication.
- Incremental processing or a documented full-refresh boundary.
- A Gold sales mart.
- A Type 2 customer dimension.
- Reconciliation metrics and operational run status.

Document recovery, rerun, and backfill behaviour. Do not use destructive cleanup against production data.
