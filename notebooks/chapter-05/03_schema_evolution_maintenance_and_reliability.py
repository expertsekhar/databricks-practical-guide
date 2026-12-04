# Databricks notebook source
# MAGIC %md
# MAGIC # Chapter 05 — Schema Evolution, Maintenance, and Reliability
# MAGIC
# MAGIC **Notebook 3: Operating Delta tables safely**

# COMMAND ----------

from pyspark.sql import functions as F
from pyspark.sql import types as T

# COMMAND ----------

# MAGIC %md
# MAGIC ## 1. Create a Delta table with a known schema

# COMMAND ----------

initial = spark.createDataFrame([
    (8101, 1001, 100.0),
    (8102, 1002, 250.0),
], ["order_id", "customer_id", "amount"])

initial.createOrReplaceTempView("gm_ch05_schema_initial")

# COMMAND ----------

# MAGIC %sql
# MAGIC CREATE OR REPLACE TABLE gm_ch05_schema_orders
# MAGIC USING DELTA
# MAGIC AS SELECT * FROM gm_ch05_schema_initial

# COMMAND ----------

# MAGIC %md
# MAGIC ## 2. Schema enforcement
# MAGIC
# MAGIC Delta validates writes against the target schema. The following mismatch is intentionally caught so the notebook can continue.

# COMMAND ----------

mismatched = spark.createDataFrame([
    (8103, 1003, 500.0, "express")
], ["order_id", "customer_id", "amount", "delivery_type"])

try:
    mismatched.write.format("delta").mode("append").saveAsTable("gm_ch05_schema_orders")
    print("Append succeeded; inspect schema and runtime behaviour.")
except Exception as exc:
    print("Append rejected as expected for a schema mismatch.")
    print(type(exc).__name__, str(exc)[:500])

# COMMAND ----------

# MAGIC %md
# MAGIC ## 3. Controlled schema evolution
# MAGIC
# MAGIC Enable schema evolution for this individual write. Prefer per-write options to broad session-level settings when practical.

# COMMAND ----------

(
    mismatched.write
    .format("delta")
    .mode("append")
    .option("mergeSchema", "true")
    .saveAsTable("gm_ch05_schema_orders")
)

display(spark.table("gm_ch05_schema_orders"))
spark.sql("DESCRIBE TABLE gm_ch05_schema_orders").show(truncate=False)

# COMMAND ----------

# MAGIC %md
# MAGIC ## 4. Inspect table metadata and history

# COMMAND ----------

# MAGIC %sql
# MAGIC DESCRIBE DETAIL gm_ch05_schema_orders

# COMMAND ----------

# MAGIC %sql
# MAGIC DESCRIBE HISTORY gm_ch05_schema_orders

# COMMAND ----------

# MAGIC %md
# MAGIC ## 5. OPTIMIZE
# MAGIC
# MAGIC OPTIMIZE rewrites data files to improve layout and reduce small-file overhead. The benefit depends on file sizes, query patterns, table size, and runtime. It consumes compute and may create new table versions.

# COMMAND ----------

# MAGIC %sql
# MAGIC OPTIMIZE gm_ch05_schema_orders

# COMMAND ----------

# MAGIC %md
# MAGIC ## 6. Z-ORDER (workload-dependent)
# MAGIC
# MAGIC Z-ORDER can colocate related values in data files to improve data skipping for suitable filter patterns. It is not a replacement for partition design and is not beneficial for every table. Use only when supported by the table/runtime and justified by query patterns.
# MAGIC
# MAGIC ```sql
# MAGIC OPTIMIZE gm_ch05_schema_orders
# MAGIC ZORDER BY (customer_id);
# MAGIC ```

# COMMAND ----------

# MAGIC %md
# MAGIC ## 7. VACUUM safety
# MAGIC
# MAGIC VACUUM removes unreferenced data files older than the retention threshold. This can make older Time Travel versions unreadable. The command is intentionally not executed in this learning notebook.
# MAGIC
# MAGIC First inspect the proposed candidates using a dry run where supported:
# MAGIC
# MAGIC ```sql
# MAGIC VACUUM gm_ch05_schema_orders DRY RUN;
# MAGIC ```
# MAGIC
# MAGIC A production VACUUM requires an approved retention policy, understanding of concurrent readers and streaming jobs, and a recovery plan. Do not disable retention-duration safety checks just to force deletion.

# COMMAND ----------

# MAGIC %md
# MAGIC ## 8. Reliability and operational checklist
# MAGIC
# MAGIC - Keep the Delta log and data files together; never manually edit the log.
# MAGIC - Use MERGE keys that are stable and deduplicate source data.
# MAGIC - Review history after important writes.
# MAGIC - Treat schema evolution as a governed contract change.
# MAGIC - Use OPTIMIZE based on measured small-file or query-layout needs.
# MAGIC - Use VACUUM only under an approved retention and recovery policy.
# MAGIC - Do not treat Time Travel as a long-term backup.
# MAGIC
# MAGIC ## Checkpoint
# MAGIC
# MAGIC You have explored schema enforcement, per-write schema evolution, table metadata, OPTIMIZE, and safe VACUUM planning.
