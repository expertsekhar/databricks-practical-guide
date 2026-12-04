# Databricks notebook source
# MAGIC %md
# MAGIC # Chapter 13.2 — Data Layout and Delta Optimisation
# MAGIC
# MAGIC Data layout influences how much data a query must read. This notebook compares partitioning, file compaction, Z-ORDER and liquid clustering concepts. Use a development table and inspect actual scan metrics before promoting changes.
# COMMAND ----------
from pyspark.sql import functions as F
# COMMAND ----------
# MAGIC %md
# MAGIC ## 1. Inspect table size and layout
# MAGIC
# MAGIC Use catalog metadata and DESCRIBE DETAIL to inspect size, file count, partition columns and table properties.
# MAGIC
# MAGIC ```sql
# MAGIC DESCRIBE DETAIL <catalog>.<schema>.gm_orders;
# MAGIC DESCRIBE HISTORY <catalog>.<schema>.gm_orders;
# MAGIC ```
# COMMAND ----------
# MAGIC %md
# MAGIC ## 2. Partitioning — choose carefully
# MAGIC
# MAGIC Partitioning can help when queries commonly filter on a low- or moderate-cardinality column and each partition remains large enough. A date partition may suit a large append-oriented fact table, but partitioning by customer_id or order_id typically creates excessive small partitions.
# MAGIC
# MAGIC ```sql
# MAGIC -- Example for a newly created table; choose partitioning only after measurement.
# MAGIC CREATE TABLE <catalog>.<schema>.gm_orders_partitioned
# MAGIC USING DELTA
# MAGIC PARTITIONED BY (order_month)
# MAGIC AS SELECT *, date_format(order_date, 'yyyy-MM') AS order_month
# MAGIC FROM <catalog>.<schema>.gm_orders;
# MAGIC ```
# COMMAND ----------
# MAGIC %md
# MAGIC ## 3. Small-file compaction with OPTIMIZE
# MAGIC
# MAGIC OPTIMIZE compacts files to improve read efficiency. It has a compute and write cost; schedule or automate it according to ingestion rate and query patterns.
# MAGIC
# MAGIC ```sql
# MAGIC OPTIMIZE <catalog>.<schema>.gm_orders;
# MAGIC ```
# COMMAND ----------
# MAGIC %md
# MAGIC ## 4. Z-ORDER for multi-dimensional data skipping
# MAGIC
# MAGIC Z-ORDER co-locates related values in files to improve data skipping for selective predicates. Choose columns that are frequently filtered and have useful selectivity. Z-ORDER is not a replacement for partitioning and should not be applied to every column.
# MAGIC
# MAGIC ```sql
# MAGIC OPTIMIZE <catalog>.<schema>.gm_orders
# MAGIC ZORDER BY (store_id, product_id);
# MAGIC ```
# COMMAND ----------
# MAGIC %md
# MAGIC ## 5. Liquid clustering
# MAGIC
# MAGIC Liquid clustering is a modern data-layout approach that supports evolving clustering keys without relying on traditional partitioning. Confirm table-feature and runtime support before creating or altering a production table. It is an alternative to partitioning/Z-ORDER strategies, not an instruction to combine every layout method.
# MAGIC
# MAGIC ```sql
# MAGIC -- Illustrative DDL; verify support in the target workspace/runtime.
# MAGIC CREATE TABLE <catalog>.<schema>.gm_orders_clustered
# MAGIC CLUSTER BY (store_id, order_date)
# MAGIC AS SELECT * FROM <catalog>.<schema>.gm_orders;
# MAGIC
# MAGIC -- For a supported existing liquid-clustered table:
# MAGIC OPTIMIZE <catalog>.<schema>.gm_orders_clustered;
# MAGIC ```
# COMMAND ----------
# MAGIC %md
# MAGIC ## 6. Compare layouts using representative predicates
# MAGIC
# MAGIC Run the same query against baseline and candidate tables. Compare bytes/files scanned, runtime, shuffle, result correctness and maintenance cost. Include both common and less-common query patterns.
# COMMAND ----------
# MAGIC %sql
# MAGIC -- Baseline predicate. Repeat against each candidate table.
# MAGIC SELECT store_id, SUM(net_amount) AS net_sales
# MAGIC FROM <catalog>.<schema>.gm_orders
# MAGIC WHERE order_date >= DATE '2026-01-01'
# MAGIC   AND order_date < DATE '2026-02-01'
# MAGIC   AND store_id = 'ST-010'
# MAGIC GROUP BY store_id;
# COMMAND ----------
# MAGIC %md
# MAGIC ## 7. Maintenance and governance
# MAGIC
# MAGIC - Monitor file counts and average file size.
# MAGIC - Avoid frequent full-table rewrites when incremental maintenance is sufficient.
# MAGIC - Consider deletion vectors, table features and retention settings when planning maintenance.
# MAGIC - Use predictive optimisation where available and appropriate; understand its scope and ownership.
# MAGIC - Coordinate maintenance with workload windows and concurrency requirements.
