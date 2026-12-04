# Chapter 10 — Databricks Structured Streaming and Real-Time Data Processing

This chapter introduces continuous and incremental data processing with Apache Spark Structured Streaming on Databricks. The GlobalMart case study evolves from scheduled batch pipelines into a real-time retail event pipeline.

## Learning outcomes

- Explain the Structured Streaming execution model and micro-batch processing.
- Read streaming data from files, Delta tables and Kafka.
- Define event-time windows, watermarks and late-data policies.
- Build streaming aggregations and streaming joins.
- Write streaming results to Delta Lake with durable checkpoints.
- Use foreachBatch for controlled batch-style operations such as Delta MERGE.
- Understand output modes, triggers, recovery and operational trade-offs.

## GlobalMart scenario

GlobalMart receives order, payment and inventory events from retail applications. Events may be delayed, duplicated or delivered out of order. The pipeline ingests source metadata, validates payloads, quarantines malformed records, deduplicates by stable event identity, aggregates sales by store and time window, and publishes curated Delta tables.

## Repository contents

| File | Purpose |
|---|---|
| 01_structured_streaming_fundamentals.py | Streaming sources, sinks, output modes, triggers and checkpoints |
| 02_event_time_watermarks_and_joins.py | Event time, windows, late data, deduplication and joins |
| 03_delta_streaming_and_foreachbatch.py | Delta streaming, foreachBatch, MERGE, recovery and operations |
| ../../exercises/chapter-10-structured-streaming.md | Practical exercises |
| ../../architecture/diagrams/chapter-10-streaming-architecture.mmd | End-to-end streaming architecture |
| ../../architecture/diagrams/chapter-10-event-time-watermark.mmd | Event-time and watermark behaviour |

## Prerequisites

- Chapters 1–9, especially Spark, Delta Lake, CDC and Workflows.
- A Databricks workspace with permissions to create Delta tables and streaming jobs.
- A Unity Catalog catalog/schema and approved storage location for checkpoints.
- For the Kafka lab, a reachable Kafka cluster, topic and approved authentication configuration.

## Important concepts

- **Event time** is when the business event occurred, not when the platform processed it.
- **Processing time** is when Spark processes the record.
- **Watermark** expresses how long the query is willing to wait for late event-time data while bounding state for supported stateful operations.
- **Checkpoint** stores progress and state needed for recovery. Treat its location as part of the query's durable identity.
- **Output mode** determines how results from a streaming aggregation are emitted: append, update or complete, subject to query support.
- **Trigger** controls when the engine processes available data. It does not change event-time semantics.

## Execution guidance

The notebooks contain runnable patterns and environment-specific templates. File and Delta examples use illustrative paths and table names. Kafka examples use placeholders for bootstrap servers, topics and secrets. Configure them in your workspace before running the Kafka sections.

For production, create a separate checkpoint location for each distinct streaming query. Do not delete or reuse a checkpoint casually: doing so can reset offsets or state and cause reprocessing. Plan schema changes and checkpoint compatibility deliberately.

Structured Streaming behaviour and supported source/sink options depend on Spark and Databricks Runtime versions. Some stateful operators, stream-stream join combinations and source options have version-specific constraints. Validate examples against your workspace runtime and official product documentation.

The repository examples have been committed as learning assets and have not been executed against a live Databricks workspace as part of this commit.
