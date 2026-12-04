# Databricks notebook source
# MAGIC %md
# MAGIC # Chapter 06 — Silver Cleansing and Data Quality
# MAGIC
# MAGIC **Notebook 2: Standardise, validate, and deduplicate Bronze records**

# COMMAND ----------

from pyspark.sql import functions as F
from pyspark.sql import Window

# COMMAND ----------

# MAGIC %md
# MAGIC ## 1. Read Bronze

# COMMAND ----------

bronze = spark.table("gm_ch06_bronze_orders")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 2. Standardise types and values
# MAGIC
# MAGIC TRY_CAST is available in supported Spark SQL versions; using PySpark cast here gives null for unparseable values in permissive conversion scenarios. Inspect invalid conversions explicitly.

# COMMAND ----------

typed = (
    bronze
    .withColumn("order_ts_parsed", F.to_timestamp("order_ts", "yyyy-MM-dd HH:mm:ss"))
    .withColumn("amount_parsed", F.col("amount").cast("decimal(18,2)"))
    .withColumn("channel_standard", F.upper(F.trim("channel")))
)

# COMMAND ----------

# MAGIC %md
# MAGIC ## 3. Define validation rules
# MAGIC
# MAGIC The rules are intentionally explicit and should be aligned to the business data contract.

# COMMAND ----------

validated = typed.withColumn(
    "_quality_error",
    F.when(F.col("order_id").isNull(), "MISSING_ORDER_ID")
     .when(F.col("customer_id").isNull(), "MISSING_CUSTOMER_ID")
     .when(F.col("order_ts_parsed").isNull(), "INVALID_ORDER_TIMESTAMP")
     .when(F.col("amount_parsed").isNull(), "INVALID_AMOUNT")
     .when(F.col("amount_parsed") < 0, "NEGATIVE_AMOUNT")
     .when(~F.col("channel_standard").isin("WEB", "STORE", "MOBILE"), "INVALID_CHANNEL")
     .otherwise(F.lit(None).cast("string"))
)

valid_records = validated.filter(F.col("_quality_error").isNull())
invalid_records = validated.filter(F.col("_quality_error").isNotNull())

# COMMAND ----------

# MAGIC %md
# MAGIC ## 4. Persist quarantine records
# MAGIC
# MAGIC Quarantine preserves rejected records and the reason they failed validation so that data owners can investigate and correct source issues.

# COMMAND ----------

(
    invalid_records.write
    .format("delta")
    .mode("overwrite")
    .option("overwriteSchema", "true")
    .saveAsTable("gm_ch06_silver_orders_quarantine")
)

display(spark.table("gm_ch06_silver_orders_quarantine"))

# COMMAND ----------

# MAGIC %md
# MAGIC ## 5. Deduplicate by business key
# MAGIC
# MAGIC Keep the latest source sequence for each order. The ordering is deterministic for this example; a production source should provide a reliable event timestamp, sequence, or version.

# COMMAND ----------

dedupe_window = Window.partitionBy("order_id").orderBy(
    F.desc("source_sequence"),
    F.desc("_ingested_at")
)

deduplicated = (
    valid_records
    .withColumn("_row_number", F.row_number().over(dedupe_window))
    .filter(F.col("_row_number") == 1)
    .drop("_row_number", "_quality_error")
)

silver = (
    deduplicated
    .select(
        "order_id",
        "customer_id",
        F.col("order_ts_parsed").alias("order_ts"),
        F.col("amount_parsed").alias("amount"),
        F.col("channel_standard").alias("channel"),
        "source_sequence",
        "_ingested_at",
        "_source_system",
        "_batch_id"
    )
)

# COMMAND ----------

# MAGIC %md
# MAGIC ## 6. Write Silver Delta table

# COMMAND ----------

(
    silver.write
    .format("delta")
    .mode("overwrite")
    .option("overwriteSchema", "true")
    .saveAsTable("gm_ch06_silver_orders")
)

display(spark.table("gm_ch06_silver_orders").orderBy("order_id"))

# COMMAND ----------

# MAGIC %md
# MAGIC ## 7. Quality metrics

# COMMAND ----------

quality_metrics = validated.agg(
    F.count("*").alias("bronze_records"),
    F.sum(F.col("_quality_error").isNull().cast("int")).alias("valid_records"),
    F.sum(F.col("_quality_error").isNotNull().cast("int")).alias("invalid_records")
)
display(quality_metrics)

# COMMAND ----------

# MAGIC %md
# MAGIC ## 8. Silver layer contract
# MAGIC
# MAGIC - One current row per order_id in this batch-oriented example.
# MAGIC - Typed timestamps and decimal amounts.
# MAGIC - Standardised channel values.
# MAGIC - Invalid rows retained in a quarantine table with a reason.
# MAGIC - Source and ingestion lineage retained for traceability.
# MAGIC
# MAGIC ## Checkpoint
# MAGIC
# MAGIC You have applied data contracts, quality validation, quarantine, deterministic deduplication, and Silver persistence.
