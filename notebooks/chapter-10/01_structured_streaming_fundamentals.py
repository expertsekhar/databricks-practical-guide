# Databricks notebook source
# MAGIC %md
# MAGIC # Chapter 10.1 — Structured Streaming Fundamentals
# MAGIC
# MAGIC Structured Streaming lets Spark express incremental computations using DataFrame and SQL APIs. Spark tracks progress and executes the query incrementally, commonly using micro-batches. Select execution mode based on latency, throughput and feature requirements.
# COMMAND ----------
# MAGIC %md
# MAGIC ## 1. Streaming query lifecycle
# MAGIC
# MAGIC A query has a source, transformations, sink, trigger and checkpoint. The checkpoint records progress and, for stateful queries, state required for recovery.
# COMMAND ----------
from pyspark.sql import functions as F
from pyspark.sql.types import StructType, StructField, StringType, DoubleType, TimestampType

order_schema = StructType([
    StructField("event_id", StringType(), True),
    StructField("order_id", StringType(), True),
    StructField("store_id", StringType(), True),
    StructField("customer_id", StringType(), True),
    StructField("event_type", StringType(), True),
    StructField("event_time", TimestampType(), True),
    StructField("amount", DoubleType(), True),
])

# Replace with governed cloud storage locations.
input_path = "/Volumes/<catalog>/<schema>/<volume>/globalmart/order-events/"
checkpoint_path = "/Volumes/<catalog>/<schema>/<volume>/checkpoints/ch10/orders-bronze/"
# COMMAND ----------
# MAGIC %md
# MAGIC ## 2. Incremental file ingestion
# MAGIC
# MAGIC The file source is useful for learning incremental ingestion. In production, define schema evolution and rescued-data handling deliberately.
# COMMAND ----------
# Uncomment after creating the input and checkpoint locations.
#
# raw_events = (
#     spark.readStream.schema(order_schema)
#     .option("maxFilesPerTrigger", 100)
#     .json(input_path)
# )
# enriched_events = (
#     raw_events
#     .withColumn("_ingested_at", F.current_timestamp())
#     .withColumn("_source_file", F.input_file_name())
# )
# query = (
#     enriched_events.writeStream.format("delta")
#     .outputMode("append")
#     .option("checkpointLocation", checkpoint_path)
#     .toTable("<catalog>.<schema>.gm_ch10_bronze_order_events")
# )
# COMMAND ----------
# MAGIC %md
# MAGIC ## 3. Kafka source
# MAGIC
# MAGIC Kafka records expose key, value, topic, partition, offset and timestamp metadata. The value is binary and must be decoded and parsed. Keep authentication material in a secret manager.
# COMMAND ----------
kafka_bootstrap_servers = "<broker-host:9092>"
kafka_topic = "globalmart.order.events"

# Configure security options according to your Kafka provider.
# kafka_stream = (
#     spark.readStream.format("kafka")
#     .option("kafka.bootstrap.servers", kafka_bootstrap_servers)
#     .option("subscribe", kafka_topic)
#     .option("startingOffsets", "latest")
#     .load()
# )
# parsed_kafka_events = (
#     kafka_stream.select(
#         F.col("key").cast("string").alias("message_key"),
#         F.col("value").cast("string").alias("payload"),
#         "topic", "partition", "offset", "timestamp"
#     )
#     .withColumn("event", F.from_json("payload", order_schema))
#     .select("message_key", "topic", "partition", "offset", "timestamp", "event.*")
# )
# COMMAND ----------
# MAGIC %md
# MAGIC ## 4. Output modes
# MAGIC
# MAGIC - **Append:** emit newly added rows. Common for append-only records and finalized window results.
# MAGIC - **Update:** emit rows whose result changed since the previous trigger. Supported only for compatible sinks and query shapes.
# MAGIC - **Complete:** emit the entire result table for each trigger. Useful for bounded-size aggregations and supported sinks.
# MAGIC
# MAGIC Support depends on the query and sink. An aggregation without a watermark may retain state and may not support append output in the same way as a watermarked aggregation.
# COMMAND ----------
# MAGIC %md
# MAGIC ## 5. Triggers
# MAGIC
# MAGIC A processing-time trigger requests execution on a recurring interval. availableNow processes data currently available and then terminates, making it useful for scheduled incremental workloads. A trigger does not promise that every record is processed at an exact wall-clock instant.
# COMMAND ----------
# Example scheduled incremental ingestion:
# query = (
#     enriched_events.writeStream.format("delta")
#     .outputMode("append")
#     .option("checkpointLocation", checkpoint_path)
#     .trigger(availableNow=True)
#     .toTable("<catalog>.<schema>.gm_ch10_bronze_order_events")
# )
# COMMAND ----------
# MAGIC %md
# MAGIC ## 6. Checkpointing and recovery
# MAGIC
# MAGIC A checkpoint is not a disposable temporary directory.
# MAGIC
# MAGIC - Use a durable, access-controlled path.
# MAGIC - Use a unique path for each distinct query.
# MAGIC - Do not share one checkpoint between unrelated queries.
# MAGIC - Preserve it across ordinary restarts of the same query.
# MAGIC - Plan intentional resets, source changes and state schema changes as controlled migrations.
# MAGIC
# MAGIC For Kafka, checkpointed offsets are part of Spark's query progress model. Kafka consumer-group offsets should not be confused with the Structured Streaming checkpoint's authoritative progress for the query.
# COMMAND ----------
# MAGIC %md
# MAGIC ## 7. Inspect query progress
# MAGIC
# MAGIC Run after starting a query in the current notebook session.
# COMMAND ----------
# for active_query in spark.streams.active:
#     print(active_query.name, active_query.status)
#     print(active_query.lastProgress)
#
# query.stop()  # Stop only when intentionally terminating the query.
# COMMAND ----------
# MAGIC %md
# MAGIC ## 8. Design checklist
# MAGIC
# MAGIC - [ ] Explicit schema and schema evolution policy.
# MAGIC - [ ] Durable and unique checkpoint location.
# MAGIC - [ ] Correct output mode for query and sink.
# MAGIC - [ ] Trigger chosen for latency and cost objectives.
# MAGIC - [ ] Source offsets and retention understood.
# MAGIC - [ ] Malformed records observable and recoverable.
# MAGIC - [ ] Query progress and failure alerts monitored.
