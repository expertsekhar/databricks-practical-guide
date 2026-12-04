# Databricks notebook source
# MAGIC %md
# MAGIC # Chapter 02 — Partitions, Shuffles, and Data Movement
# MAGIC
# MAGIC **Notebook 2: Partitions and shuffles**  
# MAGIC **Scenario:** GlobalMart orders
# MAGIC
# MAGIC This notebook demonstrates partition counts, repartitioning, coalescing, and the role of shuffle operations. The observations are workload- and runtime-dependent.

# COMMAND ----------

from pyspark.sql import functions as F

# COMMAND ----------

# MAGIC %md
# MAGIC ## 1. Create a moderate synthetic orders dataset

# COMMAND ----------

orders = (
    spark.range(0, 200_000)
    .withColumnRenamed("id", "order_id")
    .withColumn("customer_id", (F.col("order_id") % 10000).cast("long"))
    .withColumn("region",
        F.when(F.col("order_id") % 4 == 0, "East")
         .when(F.col("order_id") % 4 == 1, "West")
         .when(F.col("order_id") % 4 == 2, "North")
         .otherwise("South"))
    .withColumn("amount", F.round(F.rand(seed=23) * 1000, 2))
)

print("Initial partitions:", orders.rdd.getNumPartitions())

# COMMAND ----------

# MAGIC %md
# MAGIC ## 2. Inspect a narrow transformation

# COMMAND ----------

filtered = orders.filter(F.col("amount") > 700).select("order_id", "region", "amount")
print("Filtered partitions:", filtered.rdd.getNumPartitions())
filtered.explain(mode="formatted")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 3. Repartition
# MAGIC
# MAGIC Repartitioning redistributes data and normally causes a shuffle. Use it when a different distribution is justified by downstream work, not as a routine step.

# COMMAND ----------

repartitioned = orders.repartition(8, "region")
print("Repartitioned partitions:", repartitioned.rdd.getNumPartitions())
repartitioned.explain(mode="formatted")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 4. Coalesce
# MAGIC
# MAGIC Coalesce can reduce the number of partitions with less data movement than a full repartition. It does not guarantee perfectly balanced output partitions.

# COMMAND ----------

coalesced = repartitioned.coalesce(4)
print("Coalesced partitions:", coalesced.rdd.getNumPartitions())
coalesced.explain(mode="formatted")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 5. Observe a shuffle aggregation

# COMMAND ----------

region_summary = (
    orders.groupBy("region")
    .agg(
        F.count("*").alias("order_count"),
        F.round(F.sum("amount"), 2).alias("total_amount")
    )
)
region_summary.explain(mode="formatted")
display(region_summary)

# COMMAND ----------

# MAGIC %md
# MAGIC ## 6. Demonstrate key skew
# MAGIC
# MAGIC The synthetic dataset below deliberately assigns most records to one key. This illustrates why a highly uneven key distribution can create an imbalanced shuffle workload. Do not treat the timings as a benchmark.

# COMMAND ----------

skewed = (
    spark.range(0, 100_000)
    .withColumn(
        "join_key",
        F.when(F.col("id") < 90_000, F.lit("HOT_KEY"))
         .otherwise(F.concat(F.lit("KEY_"), (F.col("id") % 100).cast("string")))
    )
)

display(skewed.groupBy("join_key").count().orderBy(F.desc("count")).limit(10))

# COMMAND ----------

# MAGIC %md
# MAGIC ## 7. Practical guidance
# MAGIC
# MAGIC - Avoid excessive repartitioning; each shuffle has a cost.
# MAGIC - Choose partitioning based on data size, parallelism, and downstream operations.
# MAGIC - Inspect physical plans and Spark UI metrics instead of guessing.
# MAGIC - Investigate skew when a small number of tasks dominate stage duration.
# MAGIC - Use adaptive query execution where supported and enabled by the runtime.
# MAGIC - Avoid collecting large datasets to the driver.

# COMMAND ----------

# MAGIC %md
# MAGIC ## Chapter checkpoint
# MAGIC
# MAGIC You have inspected partition counts, compared repartition and coalesce, observed an aggregation shuffle, and examined an intentionally skewed key distribution.
