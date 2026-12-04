# Databricks notebook source
# MAGIC %md
# MAGIC # Chapter 06 — Medallion Architecture
# MAGIC
# MAGIC **Notebook 1: Bronze ingestion**  
# MAGIC **Scenario:** GlobalMart order events

# COMMAND ----------

from pyspark.sql import functions as F
from pyspark.sql import types as T

# COMMAND ----------

# MAGIC %md
# MAGIC ## 1. Generate source batches
# MAGIC
# MAGIC Bronze captures source-shaped records with ingestion metadata. This synthetic source includes a repeated order key to simulate an update arriving in a later batch.

# COMMAND ----------

source_schema = T.StructType([
    T.StructField("order_id", T.LongType(), True),
    T.StructField("customer_id", T.LongType(), True),
    T.StructField("order_ts", T.StringType(), True),
    T.StructField("amount", T.StringType(), True),
    T.StructField("channel", T.StringType(), True),
    T.StructField("source_sequence", T.IntegerType(), True),
])

batch_1 = [
    (9001, 1001, "2026-05-01 10:15:00", "1250.00", "WEB", 1),
    (9002, 1002, "2026-05-01 11:20:00", "750.00", "STORE", 1),
    (9003, 1003, "2026-05-01 12:05:00", "450.00", "MOBILE", 1),
    (9004, 1004, "2026-05-02 09:10:00", "1800.00", "WEB", 1),
]
batch_2 = [
    (9002, 1002, "2026-05-01 11:20:00", "825.00", "STORE", 2),
    (9005, 1005, "2026-05-02 13:45:00", "990.00", "MOBILE", 1),
]

df_batch_1 = spark.createDataFrame(batch_1, schema=source_schema)
df_batch_2 = spark.createDataFrame(batch_2, schema=source_schema)

# COMMAND ----------

# MAGIC %md
# MAGIC ## 2. Add ingestion metadata
# MAGIC
# MAGIC In production, source system, file name, ingestion timestamp, and batch ID should be populated from the actual ingestion mechanism.

# COMMAND ----------

def add_bronze_metadata(df, batch_id):
    return (
        df
        .withColumn("_ingested_at", F.current_timestamp())
        .withColumn("_source_system", F.lit("globalmart_order_service"))
        .withColumn("_batch_id", F.lit(batch_id))
    )

bronze_batch_1 = add_bronze_metadata(df_batch_1, "batch_001")
bronze_batch_2 = add_bronze_metadata(df_batch_2, "batch_002")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 3. Write Bronze table
# MAGIC
# MAGIC The notebook starts with a clean demo table. Later batches are appended to retain the source event history.

# COMMAND ----------

(
    bronze_batch_1.write
    .format("delta")
    .mode("overwrite")
    .option("overwriteSchema", "true")
    .saveAsTable("gm_ch06_bronze_orders")
)

(
    bronze_batch_2.write
    .format("delta")
    .mode("append")
    .saveAsTable("gm_ch06_bronze_orders")
)

# COMMAND ----------

# MAGIC %md
# MAGIC ## 4. Inspect Bronze records

# COMMAND ----------

bronze = spark.table("gm_ch06_bronze_orders")
display(bronze.orderBy("order_id", "source_sequence"))
print("Bronze row count:", bronze.count())

# COMMAND ----------

# MAGIC %md
# MAGIC ## 5. Review ingestion by batch

# COMMAND ----------

display(
    bronze.groupBy("_batch_id", "_source_system")
    .agg(
        F.count("*").alias("records_received"),
        F.min("_ingested_at").alias("first_ingested_at"),
        F.max("_ingested_at").alias("last_ingested_at")
    )
)

# COMMAND ----------

# MAGIC %md
# MAGIC ## 6. Bronze layer checks
# MAGIC
# MAGIC - Source records are retained, including multiple versions of an order.
# MAGIC - Ingestion metadata identifies the batch and source.
# MAGIC - Type conversion and business validation are deferred to Silver.
# MAGIC - A production pipeline should record source offsets or file identifiers and make retries idempotent.
# MAGIC
# MAGIC ## Checkpoint
# MAGIC
# MAGIC You have landed two source batches in Bronze and retained ingestion metadata and duplicate business keys for downstream processing.
