# Databricks notebook source
# MAGIC %md
# MAGIC # Chapter 20.2 — Advanced SQL Analytics and Dashboard Datasets
# MAGIC
# MAGIC Build reusable analytical queries and stable datasets for executive and operational dashboards.

# COMMAND ----------
from pyspark.sql import functions as F
from pyspark.sql.window import Window

# COMMAND ----------
# MAGIC %md
# MAGIC ## 1. Prepare GlobalMart order facts

# COMMAND ----------
orders = spark.createDataFrame([
    ("O-001","2026-11-01","NORTH","Electronics",1200.0),
    ("O-002","2026-11-01","SOUTH","Home",850.0),
    ("O-003","2026-11-02","NORTH","Electronics",1800.0),
    ("O-004","2026-11-02","WEST","Fashion",450.0),
    ("O-005","2026-11-03","SOUTH","Home",1700.0),
    ("O-006","2026-11-03","NORTH","Fashion",950.0),
], ["order_id","order_date","region","category","net_sales"]).withColumn(
    "order_date",F.to_date("order_date")
)
orders.createOrReplaceTempView("gm20_orders")

# COMMAND ----------
# MAGIC %md
# MAGIC ## 2. SQL aggregations and grouping sets

# COMMAND ----------
# MAGIC %sql
# MAGIC SELECT region, category,
# MAGIC        COUNT(*) AS order_count,
# MAGIC        SUM(net_sales) AS revenue,
# MAGIC        AVG(net_sales) AS average_order_value
# MAGIC FROM gm20_orders
# MAGIC GROUP BY GROUPING SETS ((region, category), (region), ());

# COMMAND ----------
# MAGIC %md
# MAGIC ## 3. Window functions and running totals

# COMMAND ----------
# MAGIC %sql
# MAGIC SELECT order_date, region, SUM(net_sales) AS daily_revenue,
# MAGIC        SUM(SUM(net_sales)) OVER (
# MAGIC          PARTITION BY region ORDER BY order_date
# MAGIC          ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
# MAGIC        ) AS running_revenue
# MAGIC FROM gm20_orders
# MAGIC GROUP BY order_date, region
# MAGIC ORDER BY region, order_date;

# COMMAND ----------
# MAGIC %md
# MAGIC ## 4. Rank categories by revenue

# COMMAND ----------
category_revenue = orders.groupBy("category").agg(F.sum("net_sales").alias("revenue"))
rank_window = Window.orderBy(F.desc("revenue"))
display(category_revenue.withColumn("revenue_rank",F.dense_rank().over(rank_window)))

# COMMAND ----------
# MAGIC %md
# MAGIC ## 5. Parameterised dashboard query pattern
# MAGIC
# MAGIC Databricks SQL dashboards support parameters and filters. Use query parameter markers for values; do not concatenate untrusted input into SQL strings.
# MAGIC
# MAGIC Example query pattern (configure a dashboard parameter named region):
# MAGIC
# MAGIC     SELECT order_date, SUM(net_sales) AS revenue
# MAGIC     FROM main.analytics.fact_orders
# MAGIC     WHERE region = :region
# MAGIC     GROUP BY order_date
# MAGIC     ORDER BY order_date;
# MAGIC
# MAGIC Validate parameter syntax and dashboard UI options in your workspace version.

# COMMAND ----------
# MAGIC %md
# MAGIC ## 6. Executive KPI dataset

# COMMAND ----------
kpis = orders.agg(
    F.countDistinct("order_id").alias("order_count"),
    F.sum("net_sales").alias("revenue"),
    F.avg("net_sales").alias("average_order_value")
)
display(kpis)

# COMMAND ----------
# MAGIC %md
# MAGIC ## 7. Dashboard dataset design
# MAGIC - Define a business metric owner and approved calculation.
# MAGIC - Publish one canonical measure definition for each KPI.
# MAGIC - Keep dimensions conformed across dashboards.
# MAGIC - Use aggregate tables or materialized views where justified by query patterns.
# MAGIC - Document freshness and data quality status.
# MAGIC - Avoid embedding business logic independently in every dashboard.
# MAGIC
# MAGIC ## Key takeaways
# MAGIC Reliable dashboards begin with governed metric definitions and reusable datasets, not chart configuration. Window functions and aggregations support rich analytics while canonical models protect semantic consistency.
