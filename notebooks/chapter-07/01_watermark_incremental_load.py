# Databricks notebook source
# MAGIC %md
# MAGIC # Chapter 07 — Incremental Data Processing
# MAGIC
# MAGIC **Notebook 1: Watermark-based incremental batch ingestion**

# COMMAND ----------

from pyspark.sql import functions as F
from decimal import Decimal
from pyspark.sql import types as T

# COMMAND ----------

# MAGIC %md
# MAGIC ## 1. Create a source snapshot
# MAGIC
# MAGIC A monotonically increasing source sequence is used as the extraction watermark in this controlled example. Real systems may use a database log sequence number, change version, or compound cursor.

# COMMAND ----------

source_schema = T.StructType([
    T.StructField("order_id", T.LongType(), False),
    T.StructField("customer_id", T.LongType(), False),
    T.StructField("amount", T.DecimalType(18, 2), False),
    T.StructField("source_sequence", T.LongType(), False),
])

source_rows = [
    (7001, 501, Decimal("120.00"), 1),
    (7002, 502, Decimal("250.00"), 2),
    (7003, 503, Decimal("80.00"), 3),
    (7001, 501, Decimal("135.00"), 4),
    (7004, 504, Decimal("310.00"), 5),
    (7005, 505, Decimal("95.00"), 6),
]
source = spark.createDataFrame(source_rows, schema=source_schema)

# COMMAND ----------

# MAGIC %md
# MAGIC ## 2. Initialise target and checkpoint
# MAGIC
# MAGIC The checkpoint table stores the last successfully processed source sequence for this pipeline.

# COMMAND ----------

initial = source.filter(F.col("source_sequence") <= 3)
(
    initial.write.format("delta")
    .mode("overwrite").option("overwriteSchema", "true")
    .saveAsTable("gm_ch07_incremental_orders")
)

checkpoint_schema = T.StructType([
    T.StructField("pipeline_name", T.StringType(), False),
    T.StructField("last_sequence", T.LongType(), False),
])
checkpoint = spark.createDataFrame([("orders_pipeline", 3)], checkpoint_schema)
(
    checkpoint.write.format("delta")
    .mode("overwrite").option("overwriteSchema", "true")
    .saveAsTable("gm_ch07_watermark")
)

# COMMAND ----------

# MAGIC %md
# MAGIC ## 3. Read the persisted watermark

# COMMAND ----------

last_sequence = (
    spark.table("gm_ch07_watermark")
    .filter(F.col("pipeline_name") == "orders_pipeline")
    .select("last_sequence")
    .first()["last_sequence"]
)
print("Last committed source sequence:", last_sequence)

# COMMAND ----------

# MAGIC %md
# MAGIC ## 4. Extract only new source records

# COMMAND ----------

incremental = source.filter(F.col("source_sequence") > F.lit(last_sequence))
display(incremental.orderBy("source_sequence"))

# COMMAND ----------

# MAGIC %md
# MAGIC ## 5. Apply an idempotent upsert
# MAGIC
# MAGIC Keep the newest source record per order before MERGE. Delta MERGE requires at most one source row to match a given target row.

# COMMAND ----------

from pyspark.sql.window import Window

latest_per_order = (
    incremental
    .withColumn(
        "_rn",
        F.row_number().over(
            Window.partitionBy("order_id").orderBy(F.desc("source_sequence"))
        )
    )
    .filter(F.col("_rn") == 1)
    .drop("_rn")
)
latest_per_order.createOrReplaceTempView("gm_ch07_incremental_source")

# COMMAND ----------

# MAGIC %sql
# MAGIC MERGE INTO gm_ch07_incremental_orders AS target
# MAGIC USING gm_ch07_incremental_source AS source
# MAGIC ON target.order_id = source.order_id
# MAGIC WHEN MATCHED AND source.source_sequence > target.source_sequence THEN
# MAGIC   UPDATE SET
# MAGIC     target.customer_id = source.customer_id,
# MAGIC     target.amount = source.amount,
# MAGIC     target.source_sequence = source.source_sequence
# MAGIC WHEN NOT MATCHED THEN
# MAGIC   INSERT (order_id, customer_id, amount, source_sequence)
# MAGIC   VALUES (source.order_id, source.customer_id, source.amount, source.source_sequence)

# COMMAND ----------

# MAGIC %md
# MAGIC ## 6. Advance checkpoint after the target write
# MAGIC
# MAGIC In a production orchestrator, persist the high watermark only after all target writes and validations succeed. This demo advances it after the MERGE.

# COMMAND ----------

new_watermark = incremental.agg(F.max("source_sequence").alias("max_sequence")).first()["max_sequence"]
if new_watermark is not None:
    spark.sql(f"""
      UPDATE gm_ch07_watermark
      SET last_sequence = {int(new_watermark)}
      WHERE pipeline_name = 'orders_pipeline'
    """)

# COMMAND ----------

# MAGIC %md
# MAGIC ## 7. Validate the result and rerun behaviour

# COMMAND ----------

display(spark.table("gm_ch07_incremental_orders").orderBy("order_id"))
display(spark.table("gm_ch07_watermark"))

# COMMAND ----------

# MAGIC %md
# MAGIC Re-running the same source range does not regress rows because the MERGE update condition compares source and target sequence values. The watermark prevents routine re-extraction; the conditional MERGE provides an additional idempotency guard.
# MAGIC
# MAGIC ## Checkpoint
# MAGIC
# MAGIC You have extracted changes above a persisted watermark, deduplicated the batch, merged the latest state, and advanced the checkpoint after the target write.
