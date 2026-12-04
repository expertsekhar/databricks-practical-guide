# Databricks notebook source
# MAGIC %md
# MAGIC # Chapter 07 — Delta Change Data Feed
# MAGIC
# MAGIC **Notebook 3: Read row-level changes from a Delta table**
# MAGIC
# MAGIC Delta Change Data Feed (CDF) records row-level changes made to a Delta table after CDF is enabled. Availability and syntax can depend on the Databricks Runtime and Delta Lake version.

# COMMAND ----------

from pyspark.sql import functions as F

# COMMAND ----------

# MAGIC %md
# MAGIC ## 1. Create a demonstration Delta table with CDF enabled

# COMMAND ----------

spark.sql("""
CREATE OR REPLACE TABLE gm_ch07_cdf_inventory (
  sku STRING,
  warehouse STRING,
  quantity INT,
  unit_cost DECIMAL(12,2)
)
USING DELTA
TBLPROPERTIES (delta.enableChangeDataFeed = true)
""")

spark.sql("""
INSERT INTO gm_ch07_cdf_inventory VALUES
  ('SKU-100', 'KOL', 50, 125.00),
  ('SKU-200', 'HYD', 35, 210.00),
  ('SKU-300', 'BLR', 20, 89.00)
""")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 2. Apply inserts, updates, and deletes

# COMMAND ----------

spark.sql("""
UPDATE gm_ch07_cdf_inventory
SET quantity = 42
WHERE sku = 'SKU-100' AND warehouse = 'KOL'
""")

spark.sql("""
INSERT INTO gm_ch07_cdf_inventory VALUES
  ('SKU-400', 'KOL', 15, 499.00)
""")

spark.sql("""
DELETE FROM gm_ch07_cdf_inventory
WHERE sku = 'SKU-200' AND warehouse = 'HYD'
""")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 3. Inspect table history

# COMMAND ----------

display(spark.sql("DESCRIBE HISTORY gm_ch07_cdf_inventory"))

# COMMAND ----------

# MAGIC %md
# MAGIC ## 4. Read changes by version
# MAGIC
# MAGIC Identify the version range from table history. The example reads all available changes from version 0 through the latest version. For long-lived pipelines, persist the last successfully consumed version and use it as the next starting point.

# COMMAND ----------

history = spark.sql("DESCRIBE HISTORY gm_ch07_cdf_inventory")
latest_version = history.agg(F.max("version").alias("v")).first()["v"]
print("Latest table version:", latest_version)

# COMMAND ----------

# MAGIC %md
# MAGIC Use the SQL table_changes function on runtimes that support it. If the table was just created, version 0 is the initial table version.

# COMMAND ----------

if latest_version is not None and latest_version >= 0:
    changes = spark.sql(
        f"SELECT * FROM table_changes('gm_ch07_cdf_inventory', 0, {int(latest_version)})"
    )
    display(changes.orderBy("_commit_version", "_change_type"))

# COMMAND ----------

# MAGIC %md
# MAGIC ## 5. Understand CDF metadata
# MAGIC
# MAGIC - `_change_type`: insert, update_preimage, update_postimage, or delete.
# MAGIC - `_commit_version`: Delta table version associated with the change.
# MAGIC - `_commit_timestamp`: commit timestamp.
# MAGIC
# MAGIC Consumers can use these fields to build downstream incremental projections, audit changes, or synchronise another system. Handle update preimages and postimages deliberately; do not treat both as independent new business records.

# COMMAND ----------

# MAGIC %md
# MAGIC ## 6. Operational considerations
# MAGIC
# MAGIC - Enable CDF before the changes you intend to consume; it does not retroactively create change records for earlier commits.
# MAGIC - Track the last consumed Delta version and advance it only after downstream processing succeeds.
# MAGIC - CDF data is subject to retention and table maintenance policies.
# MAGIC - For streaming consumption, use the supported Delta change feed streaming interface for the target runtime.
# MAGIC - CDF is not a substitute for source database CDC when changes must be captured before they reach Delta.
# MAGIC
# MAGIC ## Checkpoint
# MAGIC
# MAGIC You have enabled CDF, generated table changes, inspected Delta history, and queried row-level changes by version.
