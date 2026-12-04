# Databricks notebook source
# MAGIC %md
# MAGIC # Chapter 12.3 — GlobalMart End-to-End Medallion Pipeline
# MAGIC
# MAGIC This source defines Auto Loader ingestion into Bronze, quality-controlled Silver data and a Gold materialized view. Deploy it as a Lakeflow Spark Declarative Pipeline. Replace paths and identifiers with approved workspace resources.
# COMMAND ----------
from pyspark import pipelines as dp
from pyspark.sql import functions as F

ORDERS_SOURCE = "/Volumes/<catalog>/<schema>/<volume>/landing/globalmart/orders/"
ORDERS_SCHEMA_LOCATION = "/Volumes/<catalog>/<schema>/<volume>/autoloader-schema/ch12-orders/"
# COMMAND ----------
# MAGIC %md
# MAGIC ## 1. Bronze — preserve source records
# MAGIC
# MAGIC Auto Loader incrementally discovers files. The schema location persists Auto Loader schema state; pipeline-managed progress is maintained separately.
# COMMAND ----------
@dp.table(name="gm_ch12_bronze_orders", comment="Raw GlobalMart order events ingested through Auto Loader")
def bronze_orders():
    return (
        spark.readStream.format("cloudFiles")
        .option("cloudFiles.format", "json")
        .option("cloudFiles.schemaLocation", ORDERS_SCHEMA_LOCATION)
        .option("cloudFiles.schemaEvolutionMode", "rescue")
        .option("rescuedDataColumn", "_rescued_data")
        .load(ORDERS_SOURCE)
        .withColumn("_ingested_at", F.current_timestamp())
        .withColumn("_source_file", F.input_file_name())
    )
# COMMAND ----------
# MAGIC %md
# MAGIC ## 2. Silver — validate and standardise
# MAGIC
# MAGIC Expectations drop records failing mandatory checks. In production, route invalid records to a quarantine dataset as well; dropped-row metrics alone are not a durable record of rejected data.
# COMMAND ----------
@dp.table(name="gm_ch12_silver_orders", comment="Validated GlobalMart order events")
@dp.expect_or_drop("event_id_required", "event_id IS NOT NULL")
@dp.expect_or_drop("order_id_required", "order_id IS NOT NULL")
@dp.expect_or_drop("event_time_required", "event_time IS NOT NULL")
@dp.expect_or_drop("amount_non_negative", "amount IS NOT NULL AND amount >= 0")
def silver_orders():
    return (
        spark.readStream.table("gm_ch12_bronze_orders")
        .withColumn("event_date", F.to_date("event_time"))
        .withColumn("store_id", F.trim("store_id"))
    )
# COMMAND ----------
# MAGIC %md
# MAGIC ## 3. Gold — publish store-level sales
# MAGIC
# MAGIC The materialized view provides a curated daily aggregate. Incremental refresh capability depends on query and platform support.
# COMMAND ----------
@dp.materialized_view(name="gm_ch12_gold_daily_store_sales", comment="Daily GlobalMart sales and order counts by store")
def gold_daily_store_sales():
    return (
        spark.read.table("gm_ch12_silver_orders")
        .groupBy("store_id", "event_date")
        .agg(F.sum("amount").alias("gross_sales"), F.countDistinct("order_id").alias("order_count"))
    )
# COMMAND ----------
# MAGIC %md
# MAGIC ## 4. Deployment and operating model
# MAGIC
# MAGIC 1. Create a Lakeflow Spark Declarative Pipeline in the workspace.
# MAGIC 2. Add this source file to the pipeline source configuration.
# MAGIC 3. Configure target catalog/schema, pipeline identity and compute policy.
# MAGIC 4. Grant the identity read access to the landing volume and write access to the target schema.
# MAGIC 5. Configure development and production environments separately.
# MAGIC 6. Run a development update and inspect the dependency graph and event log.
# MAGIC 7. Test schema drift, malformed files, retries and controlled refresh before production promotion.
# COMMAND ----------
# MAGIC %md
# MAGIC ## 5. Production considerations
# MAGIC
# MAGIC - Align Bronze and source-file retention with audit and replay requirements.
# MAGIC - Define quarantine for invalid records and monitor rescued data.
# MAGIC - Validate whether the Gold query supports incremental refresh; review full-refresh cost otherwise.
# MAGIC - Use separate pipeline configurations for development, test and production.
# MAGIC - Avoid multiple pipelines writing to the same target without explicit ownership and concurrency design.
# MAGIC - Treat schema and table changes as reviewed data-contract changes.
# MAGIC - Monitor freshness, row counts, quality metrics and business reconciliation.
