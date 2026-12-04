# Databricks notebook source
# MAGIC %md
# MAGIC # Chapter 12.1 — Lakeflow Declarative Pipeline Fundamentals
# MAGIC
# MAGIC Lakeflow Spark Declarative Pipelines lets developers define datasets and dependencies declaratively. The engine builds a graph, plans execution and manages updates. Deploy this source as part of a Lakeflow Declarative Pipeline rather than running it as a conventional interactive notebook.
# COMMAND ----------
from pyspark import pipelines as dp
from pyspark.sql import functions as F
# COMMAND ----------
# MAGIC %md
# MAGIC ## 1. Define a streaming table
# MAGIC
# MAGIC The source Bronze table must exist and be accessible to the pipeline identity.
# COMMAND ----------
@dp.table(name="gm_ch12_silver_orders_stream", comment="Validated GlobalMart order events")
def silver_orders_stream():
    return (
        spark.readStream
        .table("<catalog>.<schema>.gm_ch11_bronze_orders")
        .filter(F.col("event_id").isNotNull())
        .filter(F.col("order_id").isNotNull())
        .filter(F.col("event_time").isNotNull())
        .withColumn("event_date", F.to_date("event_time"))
    )
# COMMAND ----------
# MAGIC %md
# MAGIC ## 2. Define a materialized view
# MAGIC
# MAGIC A materialized view stores a query result maintained by the pipeline service. It is useful for curated aggregates and transformations that are not naturally append-only.
# COMMAND ----------
@dp.materialized_view(name="gm_ch12_gold_daily_store_sales", comment="Daily sales metrics by store")
def gold_daily_store_sales():
    return (
        spark.read.table("gm_ch12_silver_orders_stream")
        .groupBy("store_id", "event_date")
        .agg(F.sum("amount").alias("gross_sales"), F.countDistinct("order_id").alias("order_count"))
    )
# COMMAND ----------
# MAGIC %md
# MAGIC ## 3. SQL interface
# MAGIC
# MAGIC These are declarative pipeline SQL statements, not arbitrary statements for a standard SQL warehouse session.
# MAGIC
# MAGIC ```sql
# MAGIC CREATE OR REFRESH STREAMING TABLE gm_ch12_silver_orders_sql
# MAGIC AS
# MAGIC SELECT event_id, order_id, store_id, event_time, amount,
# MAGIC        CAST(event_time AS DATE) AS event_date
# MAGIC FROM STREAM(<catalog>.<schema>.gm_ch11_bronze_orders)
# MAGIC WHERE event_id IS NOT NULL AND order_id IS NOT NULL AND event_time IS NOT NULL;
# MAGIC
# MAGIC CREATE OR REFRESH MATERIALIZED VIEW gm_ch12_gold_store_sales_sql
# MAGIC AS
# MAGIC SELECT store_id, event_date, SUM(amount) AS gross_sales,
# MAGIC        COUNT(DISTINCT order_id) AS order_count
# MAGIC FROM gm_ch12_silver_orders_sql
# MAGIC GROUP BY store_id, event_date;
# MAGIC ```
# COMMAND ----------
# MAGIC %md
# MAGIC ## 4. Streaming table or materialized view?
# MAGIC
# MAGIC Choose a streaming table when the dataset has streaming/incremental semantics and the source pattern supports it. Choose a materialized view for query results the platform maintains and refreshes. Do not assume every SQL expression is incrementally maintained; the engine may select incremental or full refresh strategies.
# COMMAND ----------
# MAGIC %md
# MAGIC ## 5. Pipeline design principles
# MAGIC
# MAGIC - Separate source ingestion, validation and business aggregates.
# MAGIC - Give datasets stable names and meaningful comments.
# MAGIC - Express dependencies through dataset reads.
# MAGIC - Use Unity Catalog governance and a dedicated pipeline identity.
# MAGIC - Keep environment-specific values in pipeline configuration.
# MAGIC - Test schema changes and refresh behaviour before production rollout.
