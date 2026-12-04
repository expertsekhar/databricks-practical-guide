# Databricks notebook source
# MAGIC %md
# MAGIC # Chapter 04 — Advanced SQL Analytics and Query Optimisation
# MAGIC
# MAGIC **Notebook 2: GlobalMart analytical queries**

# COMMAND ----------

from pyspark.sql import functions as F

# COMMAND ----------

customers = spark.createDataFrame([
    (1001, "Aarav Sen", "East", "Gold"),
    (1002, "Mira Rao", "South", "Silver"),
    (1003, "Kabir Das", "East", "Bronze"),
    (1004, "Anaya Iyer", "South", "Gold"),
    (1005, "Ishaan Roy", "North", "Silver"),
], ["customer_id", "customer_name", "region", "segment"])

orders = spark.createDataFrame([
    (5001, 1001, "2026-01-05", 1250.0, "web"),
    (5002, 1001, "2026-01-18", 750.0, "store"),
    (5003, 1002, "2026-01-11", 2100.0, "web"),
    (5004, 1003, "2026-01-22", 450.0, "mobile"),
    (5005, 1004, "2026-02-02", 1800.0, "store"),
    (5006, 1002, "2026-02-09", 900.0, "mobile"),
    (5007, 1005, "2026-02-12", 600.0, "web"),
], ["order_id", "customer_id", "order_date", "order_amount", "channel"])

orders = orders.withColumn("order_date", F.to_date("order_date"))
customers.createOrReplaceTempView("gm_customers")
orders.createOrReplaceTempView("gm_orders")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 1. GROUPING SETS
# MAGIC
# MAGIC GROUPING SETS computes multiple grouping levels in one query. The grouping indicators help distinguish subtotal rows from rows where a dimension value is actually NULL.

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT region,
# MAGIC        channel,
# MAGIC        GROUPING(region) AS region_is_aggregated,
# MAGIC        GROUPING(channel) AS channel_is_aggregated,
# MAGIC        COUNT(*) AS order_count,
# MAGIC        ROUND(SUM(order_amount), 2) AS revenue
# MAGIC FROM gm_orders o
# MAGIC JOIN gm_customers c USING (customer_id)
# MAGIC GROUP BY GROUPING SETS (
# MAGIC   (region, channel),
# MAGIC   (region),
# MAGIC   ()
# MAGIC )
# MAGIC ORDER BY region, channel

# COMMAND ----------

# MAGIC %md
# MAGIC ## 2. ROLLUP and CUBE
# MAGIC
# MAGIC ROLLUP produces hierarchical subtotals; CUBE produces combinations of subtotals. CUBE can expand rapidly as dimensions are added.

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT region, segment,
# MAGIC        GROUPING_ID(region, segment) AS grouping_level,
# MAGIC        COUNT(*) AS customer_count
# MAGIC FROM gm_customers
# MAGIC GROUP BY ROLLUP(region, segment)
# MAGIC ORDER BY grouping_level, region, segment

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT region, segment,
# MAGIC        GROUPING_ID(region, segment) AS grouping_level,
# MAGIC        COUNT(*) AS customer_count
# MAGIC FROM gm_customers
# MAGIC GROUP BY CUBE(region, segment)
# MAGIC ORDER BY grouping_level, region, segment

# COMMAND ----------

# MAGIC %md
# MAGIC ## 3. Window functions in SQL

# COMMAND ----------

# MAGIC %sql
# MAGIC WITH customer_revenue AS (
# MAGIC   SELECT c.customer_id,
# MAGIC          c.customer_name,
# MAGIC          c.region,
# MAGIC          SUM(o.order_amount) AS lifetime_revenue
# MAGIC   FROM gm_customers c
# MAGIC   JOIN gm_orders o ON c.customer_id = o.customer_id
# MAGIC   GROUP BY c.customer_id, c.customer_name, c.region
# MAGIC )
# MAGIC SELECT customer_id,
# MAGIC        customer_name,
# MAGIC        region,
# MAGIC        lifetime_revenue,
# MAGIC        DENSE_RANK() OVER (
# MAGIC          PARTITION BY region
# MAGIC          ORDER BY lifetime_revenue DESC
# MAGIC        ) AS regional_rank,
# MAGIC        SUM(lifetime_revenue) OVER (
# MAGIC          PARTITION BY region
# MAGIC          ORDER BY lifetime_revenue DESC
# MAGIC          ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
# MAGIC        ) AS regional_running_revenue
# MAGIC FROM customer_revenue
# MAGIC ORDER BY region, regional_rank

# COMMAND ----------

# MAGIC %md
# MAGIC ## 4. EXPLAIN query plans
# MAGIC
# MAGIC EXPLAIN FORMATTED exposes plan operators and exchanges. The precise plan depends on runtime, statistics, and configuration.

# COMMAND ----------

# MAGIC %sql
# MAGIC EXPLAIN FORMATTED
# MAGIC SELECT c.region,
# MAGIC        o.channel,
# MAGIC        COUNT(*) AS order_count,
# MAGIC        SUM(o.order_amount) AS revenue
# MAGIC FROM gm_orders o
# MAGIC JOIN gm_customers c ON o.customer_id = c.customer_id
# MAGIC WHERE o.order_amount > 500
# MAGIC GROUP BY c.region, o.channel

# COMMAND ----------

# MAGIC %md
# MAGIC ## 5. Inspect Adaptive Query Execution settings
# MAGIC
# MAGIC AQE can adapt portions of the physical plan using runtime statistics. Check the effective setting in this session; do not assume it is enabled or that every query benefits.

# COMMAND ----------

aqe_enabled = spark.conf.get("spark.sql.adaptive.enabled", "not exposed")
shuffle_partitions = spark.conf.get("spark.sql.shuffle.partitions", "not exposed")
print("AQE enabled:", aqe_enabled)
print("Shuffle partitions:", shuffle_partitions)

# COMMAND ----------

# MAGIC %md
# MAGIC ## 6. Compare explain modes using DataFrames

# COMMAND ----------

query_df = (
    orders.join(customers, on="customer_id")
    .filter(F.col("order_amount") > 500)
    .groupBy("region", "channel")
    .agg(F.count("*").alias("order_count"), F.sum("order_amount").alias("revenue"))
)

print("Extended plan:")
query_df.explain(mode="extended")
print("Formatted plan:")
query_df.explain(mode="formatted")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 7. Query engineering checklist
# MAGIC
# MAGIC - Select only required columns.
# MAGIC - Filter early where it reduces data and preserves semantics.
# MAGIC - Check join key types, uniqueness, and output row counts.
# MAGIC - Use CTEs to make multi-step logic understandable.
# MAGIC - Use GROUPING indicators to interpret subtotal rows.
# MAGIC - Inspect EXPLAIN output for exchanges, scans, and join strategies.
# MAGIC - Use Spark UI runtime metrics to validate assumptions.
# MAGIC - Treat AQE and other runtime features as configuration- and workload-dependent.
# MAGIC
# MAGIC ## Chapter checkpoint
# MAGIC
# MAGIC You have used advanced grouping constructs and SQL windows, inspected query plans, and checked AQE configuration.
