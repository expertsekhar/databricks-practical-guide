# Databricks notebook source
# MAGIC %md
# MAGIC # Chapter 03 — Joins, Aggregations, and Window Functions
# MAGIC
# MAGIC **Notebook 2: GlobalMart sales analytics**

# COMMAND ----------

from pyspark.sql import functions as F
from pyspark.sql import Window

# COMMAND ----------

customers = spark.createDataFrame([
    (1001, "Aarav Sen", "East"),
    (1002, "Mira Rao", "South"),
    (1003, "Kabir Das", "East"),
    (1004, "Anaya Iyer", "South"),
    (1005, "Ishaan Roy", "North"),
], ["customer_id", "customer_name", "region"])

orders = spark.createDataFrame([
    (5001, 1001, "2026-01-05", 1250.0),
    (5002, 1001, "2026-01-18", 750.0),
    (5003, 1002, "2026-01-11", 2100.0),
    (5004, 1003, "2026-01-22", 450.0),
    (5005, 1004, "2026-02-02", 1800.0),
    (5006, 1002, "2026-02-09", 900.0),
    (5007, 1005, "2026-02-12", 600.0),
], ["order_id", "customer_id", "order_date", "order_amount"])

orders = orders.withColumn("order_date", F.to_date("order_date"))

# COMMAND ----------

# MAGIC %md
# MAGIC ## 1. Inner join
# MAGIC
# MAGIC Join keys should have compatible types. Check expected cardinality and duplicate keys before joining production datasets.

# COMMAND ----------

customer_orders = orders.join(customers, on="customer_id", how="inner")
display(customer_orders.orderBy("order_id"))

# COMMAND ----------

# MAGIC %md
# MAGIC ## 2. Left join and unmatched records

# COMMAND ----------

left_joined = customers.join(orders, on="customer_id", how="left")
display(left_joined.orderBy("customer_id", "order_id"))

unmatched_customers = left_joined.filter(F.col("order_id").isNull()).select("customer_id", "customer_name")
display(unmatched_customers)

# COMMAND ----------

# MAGIC %md
# MAGIC ## 3. Aggregations
# MAGIC
# MAGIC Calculate customer-level and regional sales metrics.

# COMMAND ----------

customer_metrics = (
    customer_orders.groupBy("customer_id", "customer_name", "region")
    .agg(
        F.countDistinct("order_id").alias("order_count"),
        F.round(F.sum("order_amount"), 2).alias("lifetime_value"),
        F.max("order_date").alias("latest_order_date")
    )
)
display(customer_metrics.orderBy(F.desc("lifetime_value")))

# COMMAND ----------

regional_metrics = (
    customer_orders.groupBy("region")
    .agg(
        F.countDistinct("customer_id").alias("active_customers"),
        F.countDistinct("order_id").alias("orders"),
        F.round(F.sum("order_amount"), 2).alias("revenue")
    )
)
display(regional_metrics.orderBy(F.desc("revenue")))

# COMMAND ----------

# MAGIC %md
# MAGIC ## 4. Rank customers with a window
# MAGIC
# MAGIC A window function calculates values across related rows without collapsing the rows into one output row per group.

# COMMAND ----------

revenue_window = Window.partitionBy("region").orderBy(F.desc("lifetime_value"), F.asc("customer_id"))

ranked_customers = customer_metrics.withColumn(
    "regional_rank",
    F.dense_rank().over(revenue_window)
)
display(ranked_customers.orderBy("region", "regional_rank"))

# COMMAND ----------

# MAGIC %md
# MAGIC ## 5. Running total by customer

# COMMAND ----------

running_window = (
    Window.partitionBy("customer_id")
    .orderBy("order_date", "order_id")
    .rowsBetween(Window.unboundedPreceding, Window.currentRow)
)

orders_with_running_total = customer_orders.withColumn(
    "customer_running_spend",
    F.sum("order_amount").over(running_window)
)
display(orders_with_running_total.orderBy("customer_id", "order_date"))

# COMMAND ----------

# MAGIC %md
# MAGIC ## 6. Explain a window plan

# COMMAND ----------

ranked_customers.explain(mode="formatted")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Checkpoint
# MAGIC
# MAGIC You have implemented inner and left joins, unmatched-record checks, customer and regional aggregations, ranking, and running totals.
