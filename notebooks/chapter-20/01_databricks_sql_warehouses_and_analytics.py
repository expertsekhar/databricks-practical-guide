# Databricks notebook source
# MAGIC %md
# MAGIC # Chapter 20.1 — Databricks SQL Warehouses and Lakehouse Analytics
# MAGIC
# MAGIC Establish the SQL analytics foundation for GlobalMart.

# COMMAND ----------
# MAGIC %md
# MAGIC ## 1. Databricks SQL architecture
# MAGIC
# MAGIC Databricks SQL provides SQL execution and analytics over governed lakehouse data. A SQL warehouse supplies compute for queries, dashboards and supported BI clients. Unity Catalog governs discovery and access to catalogs, schemas, tables, views and functions.

# COMMAND ----------
# MAGIC %md
# MAGIC ## 2. Prepare a reproducible Gold-style dataset

# COMMAND ----------
from pyspark.sql import functions as F

sales = spark.createDataFrame([
    ("2026-11-01","NORTH","P-101","Electronics",1200.0,2),
    ("2026-11-01","SOUTH","P-102","Home",850.0,1),
    ("2026-11-02","NORTH","P-101","Electronics",1800.0,3),
    ("2026-11-02","WEST","P-103","Fashion",450.0,1),
    ("2026-11-03","SOUTH","P-102","Home",1700.0,2),
], ["sales_date","region","product_id","category","net_sales","units_sold"])

daily_sales = sales.groupBy("sales_date","region","category").agg(
    F.sum("net_sales").alias("revenue"),
    F.sum("units_sold").alias("units")
)
display(daily_sales)

# COMMAND ----------
# MAGIC %md
# MAGIC ## 3. Publish a governed analytical table
# MAGIC
# MAGIC Use an approved catalog and schema. The SQL below is a deployment template; substitute your actual Gold source and review ownership and privileges.

# COMMAND ----------
# MAGIC %sql
# MAGIC -- CREATE SCHEMA IF NOT EXISTS main.analytics;
# MAGIC -- CREATE OR REPLACE TABLE main.analytics.daily_sales
# MAGIC -- USING DELTA
# MAGIC -- AS SELECT sales_date, region, category,
# MAGIC --          SUM(net_sales) AS revenue,
# MAGIC --          SUM(units_sold) AS units
# MAGIC --    FROM main.globalmart.gold_sales
# MAGIC --   GROUP BY sales_date, region, category;

# COMMAND ----------
# MAGIC %md
# MAGIC ## 4. Create analytical views

# COMMAND ----------
# MAGIC %sql
# MAGIC -- CREATE OR REPLACE VIEW main.analytics.monthly_region_sales AS
# MAGIC -- SELECT date_trunc('MONTH', sales_date) AS sales_month,
# MAGIC --        region, SUM(revenue) AS revenue, SUM(units) AS units
# MAGIC -- FROM main.analytics.daily_sales
# MAGIC -- GROUP BY date_trunc('MONTH', sales_date), region;

# COMMAND ----------
# MAGIC %md
# MAGIC ## 5. SQL warehouse design considerations
# MAGIC - Select warehouse size using observed concurrency and query profile evidence.
# MAGIC - Choose serverless or classic/pro warehouse options based on regional availability, governance and workload requirements.
# MAGIC - Configure auto-stop and scaling according to workload patterns.
# MAGIC - Separate interactive BI, scheduled transformations and exploratory workloads where isolation is valuable.
# MAGIC - Apply Unity Catalog privileges to users and groups; warehouse access alone does not grant table access.
# MAGIC - Use service principals and approved authentication for unattended integrations.

# COMMAND ----------
# MAGIC %md
# MAGIC ## 6. Validate analytical totals

# COMMAND ----------
totals = daily_sales.agg(
    F.sum("revenue").alias("total_revenue"),
    F.sum("units").alias("total_units")
)
display(totals)

# COMMAND ----------
# MAGIC %md
# MAGIC ## Key takeaways
# MAGIC Databricks SQL is the governed consumption layer over lakehouse data. Model trusted Gold datasets, manage warehouse compute deliberately and enforce data permissions through Unity Catalog.
