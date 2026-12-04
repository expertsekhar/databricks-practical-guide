# Databricks notebook source
# MAGIC %md
# MAGIC # Chapter 02 — Apache Spark Architecture and Fundamentals
# MAGIC
# MAGIC **Notebook 1: Spark execution model**  
# MAGIC **Scenario:** GlobalMart retail analytics
# MAGIC
# MAGIC This notebook explores Spark's application model, lazy evaluation, transformations, actions, and query plans. Actual scheduling details are best inspected in the Spark UI and may differ by runtime and workload.

# COMMAND ----------

# MAGIC %md
# MAGIC ## 1. Start a Spark application
# MAGIC
# MAGIC Databricks provides a SparkSession named `spark` in notebook sessions. SparkSession is the main entry point for DataFrame and SQL operations.

# COMMAND ----------

from pyspark.sql import functions as F
from pyspark.sql import types as T

print("Spark version:", spark.version)
print("Application ID:", spark.sparkContext.applicationId)
print("Default parallelism:", spark.sparkContext.defaultParallelism)

# COMMAND ----------

# MAGIC %md
# MAGIC ## 2. Create a reproducible workload
# MAGIC
# MAGIC Use generated rows rather than a large external dataset. The record count is deliberately modest.

# COMMAND ----------

row_count = 100_000

orders = (
    spark.range(0, row_count)
    .withColumnRenamed("id", "order_id")
    .withColumn("customer_id", (F.col("order_id") % 5000).cast("long"))
    .withColumn("amount", (F.round((F.rand(seed=17) * 900) + 100, 2)))
    .withColumn(
        "channel",
        F.when(F.col("order_id") % 3 == 0, "web")
         .when(F.col("order_id") % 3 == 1, "store")
         .otherwise("mobile")
    )
)

display(orders.limit(10))

# COMMAND ----------

# MAGIC %md
# MAGIC ## 3. Transformations are lazy
# MAGIC
# MAGIC A transformation defines a new DataFrame. Spark generally does not execute the full computation until an action requires a result.

# COMMAND ----------

filtered_orders = orders.filter(F.col("amount") >= 500)
aggregated_orders = (
    filtered_orders
    .groupBy("channel")
    .agg(
        F.count("*").alias("order_count"),
        F.round(F.sum("amount"), 2).alias("revenue")
    )
)

print("Transformation DataFrames defined. No result has been requested by display/count/show yet.")
aggregated_orders.explain(mode="formatted")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 4. Trigger an action
# MAGIC
# MAGIC The count action requires Spark to execute the upstream plan. Inspect the Spark UI's Jobs and Stages tabs while running this cell.

# COMMAND ----------

qualifying_count = filtered_orders.count()
print("Orders with amount >= 500:", qualifying_count)

# COMMAND ----------

# MAGIC %md
# MAGIC ## 5. Execute an aggregation
# MAGIC
# MAGIC Grouping commonly requires data to be brought together by key. Inspect the physical plan for exchange/shuffle operators.

# COMMAND ----------

display(aggregated_orders.orderBy("channel"))
aggregated_orders.explain(mode="formatted")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 6. Narrow and wide transformations
# MAGIC
# MAGIC A narrow transformation can typically compute an output partition from a limited set of input partitions. A wide transformation requires data movement across partitions, commonly through a shuffle.
# MAGIC
# MAGIC Examples:
# MAGIC - Narrow: `filter`, `select`, many `withColumn` operations.
# MAGIC - Wide: `groupBy`, `distinct`, many joins, and repartitioning.

# COMMAND ----------

narrow_result = orders.filter(F.col("channel") == "web").select("order_id", "amount")
wide_result = orders.groupBy("channel").agg(F.avg("amount").alias("avg_amount"))

print("Narrow transformation plan:")
narrow_result.explain(mode="formatted")

print("Wide aggregation plan:")
wide_result.explain(mode="formatted")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 7. Spark SQL uses the same execution engine

# COMMAND ----------

orders.createOrReplaceTempView("globalmart_orders")

display(spark.sql("""
    SELECT channel,
           COUNT(*) AS order_count,
           ROUND(SUM(amount), 2) AS revenue
    FROM globalmart_orders
    WHERE amount >= 500
    GROUP BY channel
    ORDER BY channel
"""))

# COMMAND ----------

# MAGIC %md
# MAGIC ## 8. Chapter checkpoint
# MAGIC
# MAGIC You have created a Spark workload, defined lazy transformations, triggered actions, inspected execution plans, and compared narrow and wide operations.
# MAGIC
# MAGIC **Next notebook:** inspect partitioning and observe shuffle behaviour.
