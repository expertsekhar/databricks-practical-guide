# Databricks notebook source
# MAGIC %md
# MAGIC # Chapter 07 — Change Data Capture
# MAGIC
# MAGIC **Notebook 2: Apply ordered inserts, updates, and deletes**

# COMMAND ----------

from pyspark.sql import functions as F
from decimal import Decimal
from pyspark.sql.window import Window
from pyspark.sql import types as T

# COMMAND ----------

# MAGIC %md
# MAGIC ## 1. Create an initial target state

# COMMAND ----------

target_schema = T.StructType([
    T.StructField("product_id", T.LongType(), False),
    T.StructField("product_name", T.StringType(), True),
    T.StructField("unit_price", T.DecimalType(18, 2), True),
    T.StructField("source_version", T.LongType(), False),
])

initial_products = [
    (3001, "Coffee Maker", Decimal("2499.00"), 10),
    (3002, "Desk Lamp", Decimal("899.00"), 11),
    (3003, "Travel Mug", Decimal("499.00"), 12),
]
initial_df = spark.createDataFrame(initial_products, target_schema)
(
    initial_df.write.format("delta")
    .mode("overwrite").option("overwriteSchema", "true")
    .saveAsTable("gm_ch07_products_current")
)

# COMMAND ----------

# MAGIC %md
# MAGIC ## 2. Create a CDC event batch
# MAGIC
# MAGIC Operation codes: I = insert, U = update, D = delete. The source version represents source commit order and must be stable for each business key.

# COMMAND ----------

cdc_schema = T.StructType([
    T.StructField("product_id", T.LongType(), False),
    T.StructField("product_name", T.StringType(), True),
    T.StructField("unit_price", T.DecimalType(18, 2), True),
    T.StructField("operation", T.StringType(), False),
    T.StructField("source_version", T.LongType(), False),
])

events = [
    (3001, "Coffee Maker", Decimal("2599.00"), "U", 13),
    (3002, "Desk Lamp", Decimal("899.00"), "D", 14),
    (3004, "Air Purifier", Decimal("6999.00"), "I", 15),
    (3001, "Coffee Maker Pro", Decimal("2899.00"), "U", 16),
]
cdc = spark.createDataFrame(events, cdc_schema)

# COMMAND ----------

# MAGIC %md
# MAGIC ## 3. Validate and select the latest event per key
# MAGIC
# MAGIC A batch can contain multiple changes for one key. For a current-state target, only the latest event in the batch is applied. Preserve the original event log separately if every intermediate change is required for audit or downstream replay.

# COMMAND ----------

invalid = cdc.filter(
    (~F.col("operation").isin("I", "U", "D")) |
    (F.col("source_version").isNull()) |
    (F.col("product_id").isNull())
)
if invalid.limit(1).count() > 0:
    raise ValueError("CDC batch contains invalid events")

latest_events = (
    cdc
    .withColumn(
        "_rn",
        F.row_number().over(
            Window.partitionBy("product_id").orderBy(F.desc("source_version"))
        )
    )
    .filter(F.col("_rn") == 1)
    .drop("_rn")
)
latest_events.createOrReplaceTempView("gm_ch07_latest_product_events")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 4. Apply CDC events using Delta MERGE
# MAGIC
# MAGIC Delete events remove the current-state row. If deletion history is required, write the event to an immutable CDC audit table before applying this current-state projection.

# COMMAND ----------

# MAGIC %sql
# MAGIC MERGE INTO gm_ch07_products_current AS target
# MAGIC USING gm_ch07_latest_product_events AS source
# MAGIC ON target.product_id = source.product_id
# MAGIC WHEN MATCHED AND source.source_version > target.source_version
# MAGIC   AND source.operation = 'D' THEN DELETE
# MAGIC WHEN MATCHED AND source.source_version > target.source_version
# MAGIC   AND source.operation IN ('I', 'U') THEN UPDATE SET
# MAGIC     target.product_name = source.product_name,
# MAGIC     target.unit_price = source.unit_price,
# MAGIC     target.source_version = source.source_version
# MAGIC WHEN NOT MATCHED AND source.operation IN ('I', 'U') THEN INSERT (
# MAGIC   product_id, product_name, unit_price, source_version
# MAGIC ) VALUES (
# MAGIC   source.product_id, source.product_name, source.unit_price, source.source_version
# MAGIC )

# COMMAND ----------

# MAGIC %md
# MAGIC ## 5. Inspect current state

# COMMAND ----------

display(spark.table("gm_ch07_products_current").orderBy("product_id"))

# COMMAND ----------

# MAGIC %md
# MAGIC ## 6. Late and out-of-order events
# MAGIC
# MAGIC The source_version guard prevents an older event from overwriting a newer target state. A production pipeline should also:
# MAGIC - Persist every source event with its source transaction identifier.
# MAGIC - Reject or quarantine conflicting duplicate versions for the same key.
# MAGIC - Define how to handle a late event that arrives after a later delete.
# MAGIC - Use source-native ordering such as a database log sequence number, not an ingestion timestamp.
# MAGIC - Track delete tombstones when downstream consumers need to know that a key was removed.
# MAGIC
# MAGIC ## Checkpoint
# MAGIC
# MAGIC You have applied inserts, updates, and deletes from a CDC batch to a Delta current-state table.
