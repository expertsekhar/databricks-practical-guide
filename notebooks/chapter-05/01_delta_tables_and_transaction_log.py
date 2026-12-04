# Databricks notebook source
# MAGIC %md
# MAGIC # Chapter 05 — Delta Lake Fundamentals
# MAGIC
# MAGIC **Notebook 1: Delta tables and the transaction log**  
# MAGIC **Scenario:** GlobalMart orders

# COMMAND ----------

from pyspark.sql import functions as F
from pyspark.sql import types as T

# COMMAND ----------

# MAGIC %md
# MAGIC ## 1. Check the current catalog and schema
# MAGIC
# MAGIC The demo uses managed tables in the current schema. Confirm that you have write privileges before proceeding.

# COMMAND ----------

display(spark.sql("SELECT current_catalog() AS catalog, current_schema() AS schema"))

# COMMAND ----------

# MAGIC %md
# MAGIC ## 2. Prepare a small dataset

# COMMAND ----------

orders = spark.createDataFrame([
    (7001, 1001, "2026-03-01", "web", 1250.0, "NEW"),
    (7002, 1002, "2026-03-02", "store", 750.0, "NEW"),
    (7003, 1003, "2026-03-03", "mobile", 450.0, "NEW"),
    (7004, 1001, "2026-03-04", "web", 2100.0, "NEW"),
], ["order_id", "customer_id", "order_date", "channel", "amount", "status"])

orders = orders.withColumn("order_date", F.to_date("order_date"))
orders.createOrReplaceTempView("gm_ch05_orders_source")
display(orders)

# COMMAND ----------

# MAGIC %md
# MAGIC ## 3. Create a managed Delta table
# MAGIC
# MAGIC Delta is the default table format for Databricks managed tables unless another format is specified.

# COMMAND ----------

# MAGIC %sql
# MAGIC CREATE OR REPLACE TABLE gm_ch05_orders
# MAGIC USING DELTA
# MAGIC AS
# MAGIC SELECT * FROM gm_ch05_orders_source

# COMMAND ----------

# MAGIC %sql
# MAGIC DESCRIBE DETAIL gm_ch05_orders

# COMMAND ----------

# MAGIC %md
# MAGIC ## 4. Read the Delta table

# COMMAND ----------

delta_orders = spark.table("gm_ch05_orders")
display(delta_orders.orderBy("order_id"))
print("Rows:", delta_orders.count())

# COMMAND ----------

# MAGIC %md
# MAGIC ## 5. Inspect table history
# MAGIC
# MAGIC The transaction log records committed table changes and metadata. Do not edit files under the Delta log directory manually.

# COMMAND ----------

# MAGIC %sql
# MAGIC DESCRIBE HISTORY gm_ch05_orders

# COMMAND ----------

# MAGIC %md
# MAGIC ## 6. Inspect the underlying storage location
# MAGIC
# MAGIC DESCRIBE DETAIL reports the table location and format. For a managed table, the workspace/catalog manages the storage location.

# COMMAND ----------

detail = spark.sql("DESCRIBE DETAIL gm_ch05_orders")
display(detail.select("format", "location", "numFiles", "sizeInBytes"))

# COMMAND ----------

# MAGIC %md
# MAGIC ## 7. Parquet and Delta: conceptual comparison
# MAGIC
# MAGIC - Parquet is a columnar file format.
# MAGIC - Delta tables store Parquet data files together with a transaction log and table metadata.
# MAGIC - The log enables consistent snapshots and transactional table operations.
# MAGIC - A directory containing Parquet files is not automatically a Delta table.
# MAGIC
# MAGIC ## Checkpoint
# MAGIC
# MAGIC You created a managed Delta table, read it, and inspected its metadata and transaction history.
