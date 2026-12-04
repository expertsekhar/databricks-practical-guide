# Databricks notebook source
# MAGIC %md
# MAGIC # Chapter 13.1 — Query Plans and Spark Profiling
# MAGIC
# MAGIC Performance tuning starts with evidence. This notebook introduces explain plans, query metrics and a repeatable diagnosis process using GlobalMart sales data.
# COMMAND ----------
from pyspark.sql import functions as F
# COMMAND ----------
# MAGIC %md
# MAGIC ## 1. Load a representative workload
# MAGIC
# MAGIC Replace the example table identifiers with the GlobalMart tables available in your workspace.
# COMMAND ----------
orders = spark.table("<catalog>.<schema>.gm_orders")
stores = spark.table("<catalog>.<schema>.gm_stores")
products = spark.table("<catalog>.<schema>.gm_products")
# COMMAND ----------
# MAGIC %md
# MAGIC ## 2. Build an analytical query
# COMMAND ----------
query = (
    orders.filter((F.col("order_date") >= F.lit("2026-01-01")) & (F.col("order_date") < F.lit("2026-04-01")))
    .join(stores, "store_id", "inner")
    .join(products, "product_id", "inner")
    .groupBy("store_region", "product_category")
    .agg(F.sum("net_amount").alias("net_sales"), F.countDistinct("order_id").alias("orders"))
)
# COMMAND ----------
# MAGIC %md
# MAGIC ## 3. Inspect the plan
# MAGIC
# MAGIC Use explain modes to inspect logical and physical planning. Look for scan filters, projected columns, join strategies, exchanges, sorts and aggregate stages.
# COMMAND ----------
query.explain(mode="formatted")
# COMMAND ----------
query.explain(mode="cost")
# COMMAND ----------
# MAGIC %md
# MAGIC ## 4. Execute and inspect runtime evidence
# MAGIC
# MAGIC An explain plan is a hypothesis about execution; runtime metrics establish what happened. Run the query and inspect the Spark UI or Databricks query profile for scan volume, shuffle read/write, spill, task-duration distribution, skew and stage time.
# COMMAND ----------
result = query.collect()
print(f"Result groups: {len(result)}")
# COMMAND ----------
# MAGIC %md
# MAGIC ## 5. Compare a projection/filter-first variant
# MAGIC
# MAGIC Select only required columns and apply selective filters as early as semantics allow. Catalyst can perform many such optimisations automatically, so compare plans rather than assuming a hand-written rewrite is faster.
# COMMAND ----------
orders_narrow = (
    orders.select("order_id", "store_id", "product_id", "order_date", "net_amount")
    .filter((F.col("order_date") >= F.lit("2026-01-01")) & (F.col("order_date") < F.lit("2026-04-01")))
)
stores_narrow = stores.select("store_id", "store_region")
products_narrow = products.select("product_id", "product_category")
query_narrow = (
    orders_narrow.join(stores_narrow, "store_id")
    .join(products_narrow, "product_id")
    .groupBy("store_region", "product_category")
    .agg(F.sum("net_amount").alias("net_sales"), F.countDistinct("order_id").alias("orders"))
)
query_narrow.explain(mode="formatted")
# COMMAND ----------
# MAGIC %md
# MAGIC ## 6. Diagnostic checklist
# MAGIC
# MAGIC - **Large scan:** confirm partition/file pruning and predicate pushdown.
# MAGIC - **Large shuffle:** inspect join keys, aggregation cardinality and repartition operations.
# MAGIC - **Spill:** evaluate partition sizes, memory pressure and concurrent workloads.
# MAGIC - **Skew:** inspect task-duration and partition-size distributions.
# MAGIC - **Many tiny tasks/files:** review input layout and output partitioning.
# MAGIC - **Long planning time:** simplify generated plans and avoid excessive unions or nested projections.
# MAGIC - **High queue time:** distinguish compute saturation from query execution time.
# COMMAND ----------
# MAGIC %md
# MAGIC ## 7. Measurement discipline
# MAGIC
# MAGIC Record baseline and tuned runtime, bytes scanned, files read, shuffle bytes, spill, task skew, concurrency and compute cost. Keep data volume, runtime, cluster policy and cache conditions comparable. Do not use a single warm-cache run as the only benchmark.
