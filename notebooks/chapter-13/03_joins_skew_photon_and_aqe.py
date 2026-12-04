# Databricks notebook source
# MAGIC %md
# MAGIC # Chapter 13.3 — Joins, Skew, Photon and Adaptive Query Execution
# MAGIC
# MAGIC This notebook explores common causes of expensive joins and how to investigate them. Spark and Databricks may automatically optimise a query; validate the physical plan and runtime profile before adding manual hints or repartitioning.
# COMMAND ----------
from pyspark.sql import functions as F
from pyspark.sql import SparkSession
# COMMAND ----------
orders = spark.table("<catalog>.<schema>.gm_orders")
stores = spark.table("<catalog>.<schema>.gm_stores")
# COMMAND ----------
# MAGIC %md
# MAGIC ## 1. Inspect join strategy
# MAGIC
# MAGIC Join a fact table to a relatively small dimension. Spark may choose a broadcast hash join when the dimension is sufficiently small and statistics/configuration permit it.
# COMMAND ----------
join_df = (
    orders.select("order_id", "store_id", "net_amount")
    .join(stores.select("store_id", "store_region"), "store_id")
)
join_df.explain(mode="formatted")
# COMMAND ----------
# MAGIC %md
# MAGIC ## 2. Broadcast join — only when justified
# MAGIC
# MAGIC A broadcast hint can avoid shuffling the large side when the other side is small enough to fit safely in executor memory. Do not broadcast a dimension simply because it is called a dimension; check its actual size and runtime profile.
# COMMAND ----------
from pyspark.sql.functions import broadcast
broadcast_join = orders.join(broadcast(stores), "store_id")
broadcast_join.explain(mode="formatted")
# COMMAND ----------
# MAGIC %md
# MAGIC ## 3. Diagnose data skew
# MAGIC
# MAGIC A hot key can send a disproportionate share of rows to one task. Inspect key frequencies and task-duration distributions before selecting a mitigation.
# COMMAND ----------
key_frequency = orders.groupBy("store_id").count().orderBy(F.desc("count"))
display(key_frequency.limit(20))
# COMMAND ----------
# MAGIC %md
# MAGIC ## 4. Salting as a targeted technique
# MAGIC
# MAGIC Salting can distribute a known hot key across multiple partitions, but it increases complexity and may require replicating or expanding the matching side. Use only after confirming skew and preserve correct join semantics. AQE skew-join handling may already solve the issue.
# COMMAND ----------
# Example pattern only. Choose a deterministic salt expression appropriate to the business key.
# salt_buckets = 16
# fact_salted = orders.withColumn("salt", F.pmod(F.xxhash64("order_id"), F.lit(salt_buckets)))
# dim_salted = stores.withColumn("salt", F.explode(F.sequence(F.lit(0), F.lit(salt_buckets - 1))))
# salted_join = fact_salted.join(dim_salted, ["store_id", "salt"])
# COMMAND ----------
# MAGIC %md
# MAGIC ## 5. Adaptive Query Execution (AQE)
# MAGIC
# MAGIC AQE can re-optimise parts of a query using runtime statistics. Depending on runtime and configuration, it can coalesce shuffle partitions, change join strategies and mitigate skewed joins. Inspect the final executed plan and Spark UI to confirm what happened.
# MAGIC
# MAGIC ```python
# MAGIC # Inspect current settings; do not change production-wide settings casually.
# MAGIC spark.conf.get("spark.sql.adaptive.enabled", "not-set")
# MAGIC spark.conf.get("spark.sql.adaptive.coalescePartitions.enabled", "not-set")
# MAGIC ```
# COMMAND ----------
# MAGIC %md
# MAGIC ## 6. Photon
# MAGIC
# MAGIC Photon is Databricks' vectorised query engine for supported workloads and compute configurations. It can improve SQL and DataFrame performance, but benefits depend on operators, data types, workload shape and runtime. Compare the same workload with eligible Photon-enabled and non-Photon compute where the platform permits, and include cost in the comparison.
# COMMAND ----------
# MAGIC %md
# MAGIC ## 7. Repartition and coalesce
# MAGIC
# MAGIC Repartitioning triggers a shuffle and should be used when it improves downstream parallelism or distribution. Coalesce can reduce partitions without a full shuffle, but may create uneven tasks. Avoid inserting either operation by habit.
# COMMAND ----------
# MAGIC %md
# MAGIC ## 8. Production tuning checklist
# MAGIC
# MAGIC - Inspect the final physical plan and query profile.
# MAGIC - Confirm join cardinality, dimension size and table statistics.
# MAGIC - Check for skew, spill and long-tail tasks.
# MAGIC - Verify AQE and Photon eligibility in the actual compute configuration.
# MAGIC - Avoid unnecessary hints, repartitions and cache operations.
# MAGIC - Benchmark latency, throughput and cost with representative concurrency.
