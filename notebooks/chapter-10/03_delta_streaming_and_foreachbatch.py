# Databricks notebook source
# MAGIC %md
# MAGIC # Chapter 10.3 — Delta Streaming, foreachBatch and Production Operations
# MAGIC
# MAGIC Delta Lake can act as both a streaming source and a streaming sink. This creates a natural bridge between incremental ingestion, lakehouse transformations and downstream real-time consumers.
# COMMAND ----------
from pyspark.sql import functions as F
from delta.tables import DeltaTable

source_table = "<catalog>.<schema>.gm_ch10_bronze_order_events"
target_table = "<catalog>.<schema>.gm_ch10_silver_order_events"
checkpoint_path = "/Volumes/<catalog>/<schema>/<volume>/checkpoints/ch10/silver-orders/"
# COMMAND ----------
# MAGIC %md
# MAGIC ## 1. Read a Delta table as a stream
# MAGIC
# MAGIC A Delta streaming source processes new table versions incrementally. The source table should be append-oriented for a straightforward append stream. If the source is updated or deleted, choose an appropriate change-data strategy and configure handling deliberately.
# COMMAND ----------
# delta_stream = (
#     spark.readStream
#     .table(source_table)
#     .filter(F.col("event_id").isNotNull())
# )
#
# validated = (
#     delta_stream
#     .filter(F.col("order_id").isNotNull())
#     .filter(F.col("event_time").isNotNull())
#     .withColumn("event_date", F.to_date("event_time"))
# )
#
# stream_query = (
#     validated.writeStream
#     .format("delta")
#     .outputMode("append")
#     .option("checkpointLocation", checkpoint_path)
#     .toTable(target_table)
# )
# COMMAND ----------
# MAGIC %md
# MAGIC ## 2. Use foreachBatch for controlled MERGE operations
# MAGIC
# MAGIC foreachBatch applies a batch function to each micro-batch. It is useful when a streaming query needs an operation supported by the batch API, such as Delta MERGE. The callback may be invoked again after a failure, so its side effects must be idempotent.
# COMMAND ----------
# Example schema assumptions: event_id is stable and unique; event_version orders updates.
#
# def upsert_microbatch(batch_df, batch_id: int):
#     deduplicated = (
#         batch_df
#         .filter(F.col("event_id").isNotNull())
#         .dropDuplicates(["event_id"])
#     )
#
#     if deduplicated.isEmpty():
#         return
#
#     if spark.catalog.tableExists(target_table):
#         target = DeltaTable.forName(spark, target_table)
#         (target.alias("t")
#             .merge(deduplicated.alias("s"), "t.event_id = s.event_id")
#             .whenMatchedUpdateAll(
#                 condition="s.event_version > t.event_version"
#             )
#             .whenNotMatchedInsertAll()
#             .execute())
#     else:
#         (deduplicated.write
#             .format("delta")
#             .mode("overwrite")
#             .saveAsTable(target_table))
#
# foreach_query = (
#     delta_stream.writeStream
#     .foreachBatch(upsert_microbatch)
#     .option("checkpointLocation", checkpoint_path)
#     .outputMode("append")
#     .start()
# )
#
# Production note: confirm the target schema and concurrency model. For initial table creation,
# use a controlled deployment or bootstrap step rather than allowing concurrent first writers.
# COMMAND ----------
# MAGIC %md
# MAGIC ## 3. Change Data Feed as an incremental source
# MAGIC
# MAGIC Delta Change Data Feed (CDF) exposes row-level changes for supported Delta tables when enabled. It can be used for incremental downstream processing, but CDF retention is finite and the consumer must handle insert, update preimage/postimage and delete semantics.
# COMMAND ----------
# Enable CDF on a table where supported and approved:
# spark.sql("""
# ALTER TABLE <catalog>.<schema>.orders
# SET TBLPROPERTIES (delta.enableChangeDataFeed = true)
# """)
#
# Read CDF incrementally as a stream:
# cdf_stream = (
#     spark.readStream
#     .option("readChangeFeed", "true")
#     .table("<catalog>.<schema>.orders")
# )
#
# Filter and interpret _change_type according to downstream semantics.
# COMMAND ----------
# MAGIC %md
# MAGIC ## 4. Exactly-once, at-least-once and idempotency
# MAGIC
# MAGIC Structured Streaming coordinates source progress and sink commits through the checkpoint protocol for supported source/sink combinations. That does not make arbitrary external side effects exactly-once. A foreachBatch callback can be retried. A REST call, email, or non-transactional database write may happen more than once.
# MAGIC
# MAGIC Use stable event IDs, idempotent upserts, transactional sinks, deduplication and durable audit records. If writing to multiple systems, design a reconciliation or outbox pattern rather than assuming a distributed transaction.
# COMMAND ----------
# MAGIC %md
# MAGIC ## 5. Recovery and checkpoint lifecycle
# MAGIC
# MAGIC - Restart the same logical query with its original checkpoint for normal recovery.
# MAGIC - Do not change source semantics or stateful query shape casually while reusing a checkpoint.
# MAGIC - If a checkpoint must be reset, document the offset/start position and expected replay impact.
# MAGIC - Confirm source retention is sufficient to replay from the checkpoint's required position.
# MAGIC - Test recovery after both pre-commit and post-commit failures.
# COMMAND ----------
# MAGIC %md
# MAGIC ## 6. Operational monitoring
# MAGIC
# MAGIC Track:
# MAGIC
# MAGIC - Input rows per second and processed rows per second.
# MAGIC - Trigger and batch duration.
# MAGIC - End-to-end event latency.
# MAGIC - State-store size and watermark progression for stateful queries.
# MAGIC - Input backlog and source lag.
# MAGIC - Failed batches, retries and data-quality rejects.
# MAGIC
# MAGIC Use query progress, Spark UI, cluster metrics and platform monitoring. Alert on sustained backlog growth, repeated batch failures and freshness SLO breaches—not only on a stopped query.
# COMMAND ----------
# MAGIC %md
# MAGIC ## 7. Production readiness checklist
# MAGIC
# MAGIC - [ ] Source retention exceeds the recovery and replay objective.
# MAGIC - [ ] Checkpoint path is durable, unique and access-controlled.
# MAGIC - [ ] Event identity and deduplication policy are explicit.
# MAGIC - [ ] foreachBatch side effects are idempotent.
# MAGIC - [ ] CDF retention and delete semantics are understood.
# MAGIC - [ ] Watermark and late-event policy are agreed with business owners.
# MAGIC - [ ] Backlog, latency, state and failure metrics are monitored.
# MAGIC - [ ] Replay and checkpoint-reset procedures are documented.
