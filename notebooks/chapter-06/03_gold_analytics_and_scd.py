# Databricks notebook source
# MAGIC %md
# MAGIC # Chapter 06 — Gold Analytics and Slowly Changing Dimensions
# MAGIC
# MAGIC **Notebook 3: Publish business models from Silver**

# COMMAND ----------

from pyspark.sql import functions as F
from pyspark.sql import Window

# COMMAND ----------

# MAGIC %md
# MAGIC ## 1. Read Silver and enrich with a customer dimension

# COMMAND ----------

silver_orders = spark.table("gm_ch06_silver_orders")

customers = spark.createDataFrame([
    (1001, "Aarav Sen", "East", "Gold"),
    (1002, "Mira Rao", "South", "Silver"),
    (1003, "Kabir Das", "East", "Bronze"),
    (1004, "Anaya Iyer", "South", "Gold"),
    (1005, "Ishaan Roy", "North", "Silver"),
], ["customer_id", "customer_name", "region", "segment"])

customer_orders = silver_orders.join(customers, on="customer_id", how="left")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 2. Build a Gold daily sales aggregate
# MAGIC
# MAGIC Gold tables are designed around business consumption. This example publishes daily sales by region and channel.

# COMMAND ----------

gold_daily = (
    customer_orders
    .withColumn("order_date", F.to_date("order_ts"))
    .groupBy("order_date", "region", "channel")
    .agg(
        F.countDistinct("order_id").alias("order_count"),
        F.countDistinct("customer_id").alias("customer_count"),
        F.round(F.sum("amount"), 2).alias("revenue"),
        F.round(F.avg("amount"), 2).alias("average_order_value")
    )
)

(
    gold_daily.write
    .format("delta")
    .mode("overwrite")
    .option("overwriteSchema", "true")
    .saveAsTable("gm_ch06_gold_daily_sales")
)

display(spark.table("gm_ch06_gold_daily_sales").orderBy("order_date", "region", "channel"))

# COMMAND ----------

# MAGIC %md
# MAGIC ## 3. Create a Type 1 customer dimension
# MAGIC
# MAGIC Type 1 overwrites an attribute with its latest value. It does not preserve prior attribute values.

# COMMAND ----------

customer_snapshot_v1 = spark.createDataFrame([
    (1001, "Aarav Sen", "East", "Gold"),
    (1002, "Mira Rao", "South", "Silver"),
    (1003, "Kabir Das", "East", "Bronze"),
], ["customer_id", "customer_name", "region", "segment"])

customer_snapshot_v1.createOrReplaceTempView("gm_ch06_customer_source_v1")

# COMMAND ----------

# MAGIC %sql
# MAGIC CREATE OR REPLACE TABLE gm_ch06_customer_scd1
# MAGIC USING DELTA
# MAGIC AS SELECT * FROM gm_ch06_customer_source_v1

# COMMAND ----------

# MAGIC %md
# MAGIC Apply a changed customer profile and a new customer using MERGE.

# COMMAND ----------

customer_snapshot_v2 = spark.createDataFrame([
    (1001, "Aarav Sen", "West", "Platinum"),
    (1004, "Anaya Iyer", "South", "Gold"),
], ["customer_id", "customer_name", "region", "segment"])

customer_snapshot_v2.createOrReplaceTempView("gm_ch06_customer_source_v2")

# COMMAND ----------

# MAGIC %sql
# MAGIC MERGE INTO gm_ch06_customer_scd1 AS target
# MAGIC USING gm_ch06_customer_source_v2 AS source
# MAGIC ON target.customer_id = source.customer_id
# MAGIC WHEN MATCHED THEN UPDATE SET
# MAGIC   target.customer_name = source.customer_name,
# MAGIC   target.region = source.region,
# MAGIC   target.segment = source.segment
# MAGIC WHEN NOT MATCHED THEN INSERT (
# MAGIC   customer_id, customer_name, region, segment
# MAGIC ) VALUES (
# MAGIC   source.customer_id, source.customer_name, source.region, source.segment
# MAGIC )

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT * FROM gm_ch06_customer_scd1 ORDER BY customer_id

# COMMAND ----------

# MAGIC %md
# MAGIC ## 4. Create a Type 2 customer dimension
# MAGIC
# MAGIC Type 2 preserves history by expiring the current version and inserting a new version when tracked attributes change. This example uses a hash of tracked attributes and a two-step operation. Production pipelines should add batch identifiers, effective event timestamps, retry/idempotency handling, and concurrency controls.

# COMMAND ----------

scd2_initial = spark.createDataFrame([
    (2001, "Riya Bose", "East", "Silver"),
    (2002, "Dev Nair", "South", "Gold"),
], ["customer_id", "customer_name", "region", "segment"])

scd2_initial = (
    scd2_initial
    .withColumn("attribute_hash", F.sha2(F.concat_ws("||", "customer_name", "region", "segment"), 256))
    .withColumn("effective_from", F.current_timestamp())
    .withColumn("effective_to", F.lit(None).cast("timestamp"))
    .withColumn("is_current", F.lit(True))
)

(
    scd2_initial.write
    .format("delta")
    .mode("overwrite")
    .option("overwriteSchema", "true")
    .saveAsTable("gm_ch06_customer_scd2")
)

# COMMAND ----------

# MAGIC %md
# MAGIC ## 5. Prepare a changed and a new customer

# COMMAND ----------

scd2_changes = spark.createDataFrame([
    (2001, "Riya Bose", "West", "Gold"),
    (2003, "Arjun Pal", "North", "Bronze"),
], ["customer_id", "customer_name", "region", "segment"])

scd2_changes = scd2_changes.withColumn(
    "attribute_hash",
    F.sha2(F.concat_ws("||", "customer_name", "region", "segment"), 256)
)
scd2_changes.createOrReplaceTempView("gm_ch06_customer_changes")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 6. Expire changed current records
# MAGIC
# MAGIC Only current rows with a changed tracked-attribute hash are expired.

# COMMAND ----------

# MAGIC %sql
# MAGIC MERGE INTO gm_ch06_customer_scd2 AS target
# MAGIC USING gm_ch06_customer_changes AS source
# MAGIC ON target.customer_id = source.customer_id
# MAGIC AND target.is_current = true
# MAGIC WHEN MATCHED AND target.attribute_hash <> source.attribute_hash
# MAGIC THEN UPDATE SET
# MAGIC   target.effective_to = current_timestamp(),
# MAGIC   target.is_current = false

# COMMAND ----------

# MAGIC %md
# MAGIC ## 7. Insert new current versions
# MAGIC
# MAGIC Insert source records for which there is no current row with the same key and attribute hash. This includes brand-new customers and changed versions just expired above.

# COMMAND ----------

# MAGIC %sql
# MAGIC INSERT INTO gm_ch06_customer_scd2
# MAGIC   (customer_id, customer_name, region, segment, attribute_hash,
# MAGIC    effective_from, effective_to, is_current)
# MAGIC SELECT
# MAGIC   source.customer_id,
# MAGIC   source.customer_name,
# MAGIC   source.region,
# MAGIC   source.segment,
# MAGIC   source.attribute_hash,
# MAGIC   current_timestamp(),
# MAGIC   CAST(NULL AS TIMESTAMP),
# MAGIC   true
# MAGIC FROM gm_ch06_customer_changes AS source
# MAGIC LEFT ANTI JOIN gm_ch06_customer_scd2 AS target
# MAGIC   ON source.customer_id = target.customer_id
# MAGIC  AND target.is_current = true
# MAGIC  AND source.attribute_hash = target.attribute_hash

# COMMAND ----------

# MAGIC %md
# MAGIC ## 8. Validate Type 2 history

# COMMAND ----------

scd2 = spark.table("gm_ch06_customer_scd2")
display(scd2.orderBy("customer_id", "effective_from"))

display(
    scd2.groupBy("customer_id")
    .agg(F.sum(F.col("is_current").cast("int")).alias("current_versions"))
    .filter(F.col("current_versions") > 1)
)

# COMMAND ----------

# MAGIC %md
# MAGIC ## 9. Gold and dimension design guidance
# MAGIC
# MAGIC - Gold models should have clear business definitions and grain.
# MAGIC - Document whether measures are additive, semi-additive, or non-additive.
# MAGIC - Type 1 overwrites tracked attributes; Type 2 preserves historical versions.
# MAGIC - Define effective-time semantics and late-arriving correction rules.
# MAGIC - Validate one current dimension row per business key.
# MAGIC - Add data freshness, completeness, and reconciliation checks before serving consumers.
# MAGIC
# MAGIC ## Checkpoint
# MAGIC
# MAGIC You have published a Gold sales aggregate and implemented instructional Type 1 and Type 2 dimension patterns.
