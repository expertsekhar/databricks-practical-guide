# Chapter 10 Exercises — Structured Streaming and Real-Time Processing

Use the GlobalMart retail event scenario. Complete the design exercises first, then implement the streaming patterns in a non-production Databricks workspace.

## Exercise 1 — Design the event contract

Define an order event with:
- Stable event identifier.
- Order and customer identifiers.
- Store identifier.
- Event type.
- Event timestamp.
- Amount and currency.
- Schema version.

**Tasks**
1. Identify mandatory and optional fields.
2. Define how malformed JSON and unknown schema versions are handled.
3. Explain why event time and ingestion time should both be retained.

**Expected outcome:** a documented event contract and validation rules.

## Exercise 2 — Build an incremental file stream

1. Create a governed landing path.
2. Read JSON files using an explicit schema.
3. Add ingestion timestamp and source-file metadata.
4. Write to a Bronze Delta table.
5. Configure a unique checkpoint location.
6. Add a second batch of files and verify that only new files are processed.

**Expected outcome:** a reproducible file-to-Delta streaming pipeline.

## Exercise 3 — Connect to Kafka

Configure a Kafka source in a development environment.

1. Read key, value, topic, partition, offset and timestamp.
2. Decode the value and parse the event payload.
3. Handle malformed records.
4. Store source metadata with the event.
5. Explain how Spark checkpoint progress differs from Kafka consumer-group offset management.

**Expected outcome:** a Kafka ingestion notebook with credentials kept outside source control.

## Exercise 4 — Event-time aggregation

Create five-minute sales windows by store.

1. Use event time, not ingestion time.
2. Add an agreed watermark.
3. Compare append and update output modes where supported.
4. Send deliberately late events.
5. Document which results can be updated and which late events require reconciliation.

**Expected outcome:** a windowed Delta aggregate and a late-data policy.

## Exercise 5 — Deduplication and state management

Generate duplicate events with the same event ID and different arrival times.

1. Deduplicate using stable event identity.
2. Add a watermark.
3. Observe state growth and eviction behaviour.
4. Explain the trade-off between late-event tolerance and state size.
5. Design a batch correction for events arriving beyond the watermark.

**Expected outcome:** a deduplication strategy with a measured lateness assumption.

## Exercise 6 — Stream-static and stream-stream joins

1. Enrich orders with a store dimension.
2. Correlate order-created events with payment-authorised events within a bounded time interval.
3. Add event-time constraints and watermarks.
4. Test missing payments, duplicate payments and delayed events.
5. Describe how dimension updates affect a running stream-static query.

**Expected outcome:** two join examples and documented state/recovery considerations.

## Exercise 7 — Delta MERGE with foreachBatch

1. Implement a foreachBatch callback.
2. Use a stable event key and source version.
3. Make the callback idempotent.
4. Simulate a failure after a target write.
5. Restart the query from its checkpoint and verify no duplicate business records are created.

**Expected outcome:** an idempotent streaming upsert implementation.

## Exercise 8 — Operational monitoring

Define alerts for:
- Sustained input backlog.
- Event freshness SLO breach.
- Repeated micro-batch failure.
- State-store growth.
- High malformed-record rate.
- Unexpectedly low throughput.

**Expected outcome:** a monitoring matrix with thresholds, owner, severity and response action.

## Review questions

1. What is the difference between event time and processing time?
2. What does a watermark bound, and what does it not guarantee?
3. Why should every streaming query have its own checkpoint?
4. Why can a foreachBatch callback be executed more than once?
5. When is availableNow preferable to a continuously running trigger?
6. Why does a checkpoint reset require an explicit replay plan?
7. What is the difference between a stream-static join and a stream-stream join?
8. Why is exactly-once processing not guaranteed for arbitrary external side effects?

## Suggested solution principles

- Retain source metadata and ingestion timestamps for traceability.
- Use stable event IDs and explicit event-time semantics.
- Choose watermarks from measured lateness distributions and business completeness requirements.
- Keep checkpoints durable and unique per query.
- Make all retriable writes idempotent.
- Monitor freshness, backlog, throughput, state and data quality together.
- Use a correction or reconciliation workflow for events arriving outside the accepted watermark.
