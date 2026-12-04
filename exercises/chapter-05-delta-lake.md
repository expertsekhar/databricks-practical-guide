# Chapter 05 — Delta Lake Exercises

## Exercise 1 — Delta architecture
1. Explain the roles of Parquet data files and the Delta transaction log.
2. Describe how a Delta reader identifies a consistent table snapshot.
3. Explain why manually deleting transaction log files is unsafe.
4. Compare a plain Parquet directory with a Delta table.

## Exercise 2 — Transactional DML
1. Create a Delta table for GlobalMart orders.
2. Insert two new orders.
3. Update the status of an existing order.
4. Delete a test order and inspect the table history.
5. Explain why a logical DELETE does not necessarily immediately remove the old physical data file.

## Exercise 3 — MERGE
1. Prepare a source dataset containing updates and new order IDs.
2. Deduplicate the source on the merge key.
3. Implement an upsert using MERGE.
4. Add a WHEN NOT MATCHED BY SOURCE clause in a separate experiment only after defining its intended deletion or status semantics.
5. Verify row counts and history before and after the merge.

## Exercise 4 — Time Travel
1. Record the table version after each write.
2. Read an earlier version using VERSION AS OF or versionAsOf.
3. Compare the old and current snapshots.
4. Explain why Time Travel availability depends on retention of both log and data files.
5. Explain why Time Travel is not a backup strategy.

## Exercise 5 — Schema enforcement and evolution
1. Attempt to append a DataFrame with an additional column.
2. Observe the schema enforcement behaviour.
3. Repeat with a per-write mergeSchema option.
4. Document the resulting schema and history.
5. Explain why automatic schema evolution should be governed in production.

## Exercise 6 — Maintenance and safety
1. Inspect table detail and file counts.
2. Run OPTIMIZE on a suitable test table if your workspace supports it.
3. Compare metadata and query plans before and after.
4. Run VACUUM DRY RUN where supported.
5. Document the retention policy and operational approvals required before an actual VACUUM.

## Extension challenge — GlobalMart order lifecycle
Build a repeatable order pipeline that:
- Ingests a new batch of order changes.
- Validates and deduplicates source keys.
- Applies inserts and updates with MERGE.
- Records table history and validation counts.
- Demonstrates reading an earlier version.
- Documents schema-change and retention policies.

Include a rollback/recovery discussion. Do not implement destructive cleanup against production data.
