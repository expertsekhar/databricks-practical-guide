# Databricks notebook source
# MAGIC %md
# MAGIC # Chapter 10.2 — Event Time, Watermarks and Streaming Joins
# MAGIC
# MAGIC Real-world events are not guaranteed to arrive in event-time order. Mobile devices may be offline, networks may retry messages and upstream services may buffer events. Event-time processing makes business time semantics explicit.
# COMMAND ----------
from pyspark.sql import functions as F
from pyspark.sql.types import StructType, StructField, StringType, TimestampType, DoubleType

event_schema = StructType([
    StructField("event_id", StringType(), True),
    StructField("order_id", StringType(), True),
    StructField("store_id", StringType(), True),
    StructField("event_time", TimestampType(), True),
    StructField("amount", DoubleType(), True),
])
# A streaming DataFrame for illustration. Replace with a real source.
# events = spark.readStream.schema(event_schema).json("/Volumes/<catalog>/<schema>/<volume>/globalmart/order-events/")
# COMMAND ----------
# MAGIC %md
# MAGIC ## 1. Processing time versus event time
# MAGIC
# MAGIC Suppose an order is created at 10:02 but reaches the platform at 10:11. Processing-time windows place it in the later arrival interval; event-time windows place it in the business interval in which it occurred.
# COMMAND ----------
# MAGIC %md
# MAGIC ## 2. Windowed aggregation with watermark
# MAGIC
# MAGIC This calculates sales by store in five-minute event-time windows. A ten-minute watermark expresses the maximum expected lateness for state-management purposes. Records later than the watermark may be dropped from the stateful aggregation; this is not a guarantee that every event arriving within exactly ten minutes is always accepted under every execution condition.
# COMMAND ----------
# windowed_sales = (
#     events.filter(F.col("event_time").isNotNull())
#     .withWatermark("event_time", "10 minutes")
#     .groupBy(F.window("event_time", "5 minutes"), F.col("store_id"))
#     .agg(
#         F.sum("amount").alias("window_sales"),
#         F.countDistinct("order_id").alias("orders")
#     )
# )
# window_query = (
#     windowed_sales.writeStream.format("delta")
#     .outputMode("append")
#     .option("checkpointLocation", "/Volumes/<catalog>/<schema>/<volume>/checkpoints/ch10/store-sales-window/")
#     .toTable("<catalog>.<schema>.gm_ch10_store_sales_5m")
# )
# COMMAND ----------
# MAGIC %md
# MAGIC ## 3. Deduplicate streaming events
# MAGIC
# MAGIC A stable event identifier is preferable to deduplicating on an entire payload. With a watermark, Spark can evict deduplication state for old event-time data.
# COMMAND ----------
# Newer Spark versions provide dropDuplicatesWithinWatermark.
# deduplicated_events = (
#     events.withWatermark("event_time", "2 hours")
#     .dropDuplicatesWithinWatermark(["event_id"])
# )
#
# Alternative pattern supported by a wider range of versions:
# deduplicated_events = (
#     events.withWatermark("event_time", "2 hours")
#     .dropDuplicates(["event_id", "event_time"])
# )
# COMMAND ----------
# MAGIC %md
# MAGIC ## 4. Late data strategy
# MAGIC
# MAGIC 1. Define a lateness distribution from observed source behaviour.
# MAGIC 2. Set the watermark based on the required completeness objective.
# MAGIC 3. Measure late and malformed events separately.
# MAGIC 4. Decide whether very late events are dropped, sent to a correction stream or handled by batch reconciliation.
# MAGIC 5. Document how historical aggregates are corrected.
# MAGIC
# MAGIC Watermarks do not automatically create a dead-letter queue for records that arrive too late. Implement a separate audit or reconciliation strategy where required.
# COMMAND ----------
# MAGIC %md
# MAGIC ## 5. Stream-static joins
# MAGIC
# MAGIC A stream-static join enriches incoming events with a bounded reference dataset, such as a store dimension. Refresh and consistency behaviour should be designed explicitly; the dimension snapshot used by a running query may not automatically update as expected.
# COMMAND ----------
# store_dimension = spark.table("<catalog>.<schema>.dim_store")
# enriched = events.join(store_dimension, on="store_id", how="left")
# COMMAND ----------
# MAGIC %md
# MAGIC ## 6. Stream-stream joins
# MAGIC
# MAGIC Stream-stream joins are stateful because Spark retains records from one side while waiting for matches from the other. Time constraints and watermarks are important to bound the state. This example correlates an order with a payment authorised within 30 minutes.
# COMMAND ----------
# orders_stream = (
#     spark.readStream.format("delta").table("<catalog>.<schema>.order_events")
#     .withWatermark("order_event_time", "30 minutes")
# )
# payments_stream = (
#     spark.readStream.format("delta").table("<catalog>.<schema>.payment_events")
#     .withWatermark("payment_event_time", "30 minutes")
# )
# correlated = orders_stream.alias("o").join(
#     payments_stream.alias("p"),
#     (F.col("o.order_id") == F.col("p.order_id")) &
#     (F.col("p.payment_event_time") >= F.col("o.order_event_time")) &
#     (F.col("p.payment_event_time") <= F.col("o.order_event_time") + F.expr("INTERVAL 30 MINUTES")),
#     "inner"
# )
# COMMAND ----------
# MAGIC %md
# MAGIC ## 7. State and performance considerations
# MAGIC
# MAGIC - Keep state bounded with event-time constraints and watermarks where semantically valid.
# MAGIC - Avoid unnecessarily high-cardinality grouping keys.
# MAGIC - Monitor state rows, state memory and batch duration.
# MAGIC - Choose window sizes that match the business question.
# MAGIC - Do not increase the watermark merely to hide upstream delivery problems.
# MAGIC - Test duplicate, out-of-order and very late events.
# MAGIC
# MAGIC ## Review
# MAGIC
# MAGIC Explain why a watermark is not simply a timer that waits before processing each record. Describe how you would correct a daily sales aggregate if an event arrived after the agreed lateness threshold.
