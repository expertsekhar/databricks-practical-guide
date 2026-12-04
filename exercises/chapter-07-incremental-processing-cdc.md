# Chapter 07 — Incremental Processing and CDC Exercises

## Exercise 1 — Choose an incremental strategy
For each source, choose full refresh, watermark extraction, log-based CDC, or file-based incremental ingestion:
1. A small reference table with 200 rows.
2. A high-volume transactional database with a transaction log.
3. A daily CSV export with a reliable modified timestamp.
4. A source that can only provide periodic full snapshots.

Explain the trade-offs and recovery strategy.

## Exercise 2 — Watermark processing
1. Build a source table with a stable sequence or modification cursor.
2. Persist a pipeline watermark.
3. Extract only records above the watermark.
4. Deduplicate by business key using deterministic ordering.
5. MERGE the latest state into a Delta target.
6. Advance the checkpoint only after successful target processing.
7. Simulate a retry and prove that the target does not regress.

## Exercise 3 — CDC event application
1. Generate I, U, and D events.
2. Include a source-native version or log sequence.
3. Apply events to a current-state Delta table with MERGE.
4. Test multiple events for the same key in one batch.
5. Test an older event arriving after a newer event.
6. Explain how delete tombstones should be retained for audit and downstream propagation.

## Exercise 4 — Delta Change Data Feed
1. Enable CDF on a Delta table.
2. Apply insert, update, and delete operations.
3. Read changes for a known version range.
4. Interpret insert, update_preimage, update_postimage, and delete.
5. Design a consumer checkpoint based on Delta commit version.
6. Explain retention and replay implications.

## Exercise 5 — Production resilience
Design a recovery plan for a pipeline that fails after writing the target but before updating its checkpoint. Address:
- Idempotent sink operations.
- Duplicate event handling.
- Source offsets and target commit identifiers.
- Checkpoint advancement.
- Concurrent pipeline runs.
- Backfill and replay.
- Data reconciliation and alerting.

## Extension challenge — GlobalMart order CDC
Build a repeatable CDC pipeline for GlobalMart orders with:
- A durable raw event log.
- Source transaction sequence and event identity.
- Insert, update, and delete handling.
- Deterministic ordering per business key.
- A Delta current-state table.
- A delete/tombstone audit table.
- A consumer checkpoint.
- Reconciliation between source events and target state.

Document the semantics for late-arriving events, duplicate deliveries, and schema changes.
