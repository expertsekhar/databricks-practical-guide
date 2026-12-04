# Databricks notebook source
# MAGIC %md
# MAGIC # Chapter 05 — Delta DML, MERGE, and Time Travel
# MAGIC
# MAGIC **Notebook 2: Managing changing GlobalMart data**

# COMMAND ----------

from pyspark.sql import functions as F

# COMMAND ----------

# MAGIC %md
# MAGIC ## 1. Create a repeatable starting table

# COMMAND ----------

base_orders = spark.createDataFrame([
    (7101, 1001, "2026-04-01", 1200.0, "NEW"),
    (7102, 1002, "2026-04-02", 800.0, "NEW"),
    (7103, 1003, "2026-04-03", 450.0, "NEW"),
], ["order_id", "customer_id", "order_date", "amount", "status"])

base_orders = base_orders.withColumn("order_date", F.to_date("order_date"))
base_orders.createOrReplaceTempView("gm_ch05_dml_source")

# COMMAND ----------

# MAGIC %sql
# MAGIC CREATE OR REPLACE TABLE gm_ch05_dml_orders
# MAGIC USING DELTA
# MAGIC AS SELECT * FROM gm_ch05_dml_source

# COMMAND ----------

# MAGIC %md
# MAGIC ## 2. INSERT new records

# COMMAND ----------

# MAGIC %sql
# MAGIC INSERT INTO gm_ch05_dml_orders
# MAGIC VALUES (7104, 1004, DATE'2026-04-04', 1650.0, 'NEW')

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT * FROM gm_ch05_dml_orders ORDER BY order_id

# COMMAND ----------

# MAGIC %md
# MAGIC ## 3. UPDATE records

# COMMAND ----------

# MAGIC %sql
# MAGIC UPDATE gm_ch05_dml_orders
# MAGIC SET status = 'PROCESSING'
# MAGIC WHERE order_id = 7101

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT order_id, status FROM gm_ch05_dml_orders ORDER BY order_id

# COMMAND ----------

# MAGIC %md
# MAGIC ## 4. DELETE a record
# MAGIC
# MAGIC DELETE is a transactional table operation. It does not necessarily mean the old data file is immediately physically removed.

# COMMAND ----------

# MAGIC %sql
# MAGIC DELETE FROM gm_ch05_dml_orders
# MAGIC WHERE order_id = 7103

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT * FROM gm_ch05_dml_orders ORDER BY order_id

# COMMAND ---------- ----------

# MAGIC %md
# MAGIC ## 5. MERGE for upserts
# MAGIC
# MAGIC MERGE matches source rows to target rows and applies the configured actions. The source should be deduplicated on the merge key so that a target row is not ambiguously matched by multiple source rows.

# COMMAND ----------

updates = spark.createDataFrame([
    (7101, 1001, "2026-04-01", 1350.0, "SHIPPED"),
    (7105, 1005, "2026-04-05", 990.0, "NEW"),
], ["order_id", "customer_id", "order_date", "amount", "status"])
updates = updates.withColumn("order_date", F.to_date("order_date"))
updates.createOrReplaceTempView("gm_ch05_order_updates")

# COMMAND ----------

# MAGIC %sql
# MAGIC MERGE INTO gm_ch05_dml_orders AS target
# MAGIC USING gm_ch05_order_updates AS source
# MAGIC ON target.order_id = source.order_id
# MAGIC WHEN MATCHED THEN UPDATE SET
# MAGIC   target.customer_id = source.customer_id,
# MAGIC   target.order_date = source.order_date,
# MAGIC   target.amount = source.amount,
# MAGIC   target.status = source.status
# MAGIC WHEN NOT MATCHED THEN INSERT (
# MAGIC   order_id, customer_id, order_date, amount, status
# MAGIC ) VALUES (
# MAGIC   source.order_id, source.customer_id, source.order_date,
# MAGIC   source.amount, source.status
# MAGIC )

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT * FROM gm_ch05_dml_orders ORDER BY order_id

# COMMAND ----------

# MAGIC %md
# MAGIC ## 6. Review transaction history

# COMMAND ----------

# MAGIC %sql
# MAGIC DESCRIBE HISTORY gm_ch05_dml_orders

# COMMAND ----------

# MAGIC %md
# MAGIC ## 7. Time Travel by version
# MAGIC
# MAGIC Read an earlier committed snapshot. The version number below is derived from the table history at runtime, rather than assuming a fixed version.

# COMMAND ----------

history = spark.sql("DESCRIBE HISTORY gm_ch05_dml_orders")
display(history.select("version", "timestamp", "operation", "operationParameters"))

# COMMAND ----------

latest_version = history.agg(F.max("version").alias("v")).first()["v"]
if latest_version is not None and latest_version >= 1:
    prior_version = latest_version - 1
    prior_snapshot = (
        spark.read.format("delta")
        .option("versionAsOf", prior_version)
        .table("gm_ch05_dml_orders")
    )
    print("Reading version:", prior_version)
    display(prior_snapshot.orderBy("order_id"))
else:
    print("No earlier version is available in this table history.")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 8. Time Travel with SQL
# MAGIC
# MAGIC Replace the version with one returned by DESCRIBE HISTORY when exploring interactively.
# MAGIC
# MAGIC ```sql
# MAGIC SELECT * FROM gm_ch05_dml_orders VERSION AS OF 1;
# MAGIC ```
# MAGIC
# MAGIC ## Checkpoint
# MAGIC
# MAGIC You have inserted, updated, deleted, merged, inspected history, and queried an earlier table version.
