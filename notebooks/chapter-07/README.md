# Chapter 07 — Incremental Data Processing and Change Data Capture

## Learning objectives
- Distinguish full refreshes, incremental loads, and change data capture.
- Implement a watermark-driven incremental batch.
- Apply insert, update, and delete events to Delta tables with MERGE.
- Handle duplicate, late, and out-of-order events using deterministic source ordering.
- Understand idempotency, checkpointing, replay, and recovery.
- Enable and query Delta Change Data Feed (CDF) where supported.

## Prerequisites
Complete Chapters 01–06. Use a Databricks workspace with write access to the current catalog and schema.

## Notebooks
1. `01_watermark_incremental_load.py` — process records above a persisted source-sequence watermark.
2. `02_cdc_events_and_delta_merge.py` — apply an ordered CDC event stream, including deletes, to a Delta target.
3. `03_delta_change_data_feed.py` — enable CDF and inspect row-level changes produced by Delta operations.

## Demo tables
All objects use the `gm_ch07_` prefix and are created in the current catalog/schema. They are disposable learning assets, not production tables.

## Important production considerations
- A watermark is meaningful only when the source ordering field is reliable and monotonically comparable for the extraction scope.
- Commit the checkpoint only after the target write succeeds. If target mutation and checkpoint mutation are separate transactions, design retries to be idempotent.
- Use a composite ordering key when a timestamp alone is not unique, such as (commit_lsn, row_sequence).
- Do not assume event arrival order is source change order.
- A delete event should be retained in an audit or tombstone stream if downstream consumers need deletion lineage.
- CDF retention follows Delta table retention and maintenance behaviour; consume it within the configured retention window.
- Exactly-once outcomes require coordinated source offsets, deterministic processing, and idempotent sinks; a MERGE statement alone does not guarantee end-to-end exactly-once delivery.
