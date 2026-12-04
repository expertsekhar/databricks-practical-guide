# Databricks notebook source
# MAGIC %md
# MAGIC # Chapter 04 — Spark SQL and Advanced Query Engineering
# MAGIC
# MAGIC **Notebook 1: SQL fundamentals for GlobalMart**

# COMMAND ----------

from pyspark.sql import functions as F

# COMMAND ----------

# MAGIC %md
# MAGIC ## 1. Create sample business data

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
# MAGIC ## 2. Query a temporary view
# MAGIC
# MAGIC A local temporary view is available within the current SparkSession.

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT region, segment, COUNT(*) AS customer_count
# MAGIC FROM gm_customers
# MAGIC GROUP BY region, segment
# MAGIC ORDER BY region, segment

# COMMAND ----------

# MAGIC %md
# MAGIC ## 3. Global temporary view
# MAGIC
# MAGIC A global temporary view is visible across SparkSessions in the same Spark application. It is referenced using the `global_temp` database and is not a permanent catalog table.

# COMMAND ----------

customers.createOrReplaceGlobalTempView("gm_customers_global")

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT customer_id, customer_name, region
# MAGIC FROM global_temp.gm_customers_global
# MAGIC ORDER BY customer_id

# COMMAND ----------

# MAGIC %md
# MAGIC ## 4. Common table expressions
# MAGIC
# MAGIC CTEs give complex SQL a readable structure and can help separate logical steps.

# COMMAND ----------

# MAGIC %sql
# MAGIC WITH customer_spend AS (
# MAGIC   SELECT customer_id,
# MAGIC          COUNT(*) AS order_count,
# MAGIC          SUM(order_amount) AS lifetime_spend
# MAGIC   FROM gm_orders
# MAGIC   GROUP BY customer_id
# MAGIC ),
# MAGIC customer_profile AS (
# MAGIC   SELECT customer_id, customer_name, region, segment
# MAGIC   FROM gm_customers
# MAGIC )
# MAGIC SELECT p.customer_id,
# MAGIC        p.customer_name,
# MAGIC        p.region,
# MAGIC        p.segment,
# MAGIC        COALESCE(s.order_count, 0) AS order_count,
# MAGIC        ROUND(COALESCE(s.lifetime_spend, 0), 2) AS lifetime_spend
# MAGIC FROM customer_profile p
# MAGIC LEFT JOIN customer_spend s
# MAGIC   ON p.customer_id = s.customer_id
# MAGIC ORDER BY lifetime_spend DESC

# COMMAND ----------

# MAGIC %md
# MAGIC ## 5. Joins and unmatched rows

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT c.customer_id, c.customer_name, o.order_id, o.order_amount
# MAGIC FROM gm_customers c
# MAGIC LEFT JOIN gm_orders o
# MAGIC   ON c.customer_id = o.customer_id
# MAGIC ORDER BY c.customer_id, o.order_id

# COMMAND ----------

# MAGIC %md
# MAGIC ## 6. Subqueries and conditional expressions

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT customer_id,
# MAGIC        customer_name,
# MAGIC        segment,
# MAGIC        CASE
# MAGIC          WHEN segment = 'Gold' THEN 'Priority'
# MAGIC          WHEN segment = 'Silver' THEN 'Growth'
# MAGIC          ELSE 'Standard'
# MAGIC        END AS service_tier
# MAGIC FROM gm_customers
# MAGIC WHERE customer_id IN (
# MAGIC   SELECT DISTINCT customer_id
# MAGIC   FROM gm_orders
# MAGIC   WHERE order_amount >= 1000
# MAGIC )
# MAGIC ORDER BY customer_id

# COMMAND ----------

# MAGIC %md
# MAGIC ## 7. SQL and DataFrame interoperability

# COMMAND ----------

sql_summary = spark.sql("""
    SELECT channel,
           COUNT(*) AS order_count,
           ROUND(AVG(order_amount), 2) AS average_order_value
    FROM gm_orders
    GROUP BY channel
""")

display(sql_summary)
sql_summary.explain(mode="formatted")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Checkpoint
# MAGIC
# MAGIC You have created local and global temporary views, used CTEs and subqueries, joined customer and order data, and moved between SQL and DataFrames.
