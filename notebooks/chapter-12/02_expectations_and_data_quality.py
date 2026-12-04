# Databricks notebook source
# MAGIC %md
# MAGIC # Chapter 12.2 — Expectations and Data Quality
# MAGIC
# MAGIC Pipeline expectations attach quality rules to datasets. Depending on the action, invalid records can be retained with metrics, dropped, or cause the update to fail. Each rule should have an owner and remediation path.
# COMMAND ----------
from pyspark import pipelines as dp
from pyspark.sql import functions as F
# COMMAND ----------
# MAGIC %md
# MAGIC ## 1. Observe quality while retaining rows
# MAGIC
# MAGIC The default expectation records rule outcomes in pipeline metrics while retaining rows.
# COMMAND ----------
@dp.table(name="gm_ch12_silver_orders_observed", comment="Orders with quality metrics")
@dp.expect("valid_order_id", "order_id IS NOT NULL")
@dp.expect("non_negative_amount", "amount >= 0")
def silver_orders_observed():
    return spark.readStream.table("<catalog>.<schema>.gm_ch11_bronze_orders")
# COMMAND ----------
# MAGIC %md
# MAGIC ## 2. Drop invalid rows
# MAGIC
# MAGIC Use drop semantics when invalid records must not flow into the curated dataset. Monitor expectation metrics and retain a quarantine path when investigation is required.
# COMMAND ----------
@dp.table(name="gm_ch12_silver_orders_valid", comment="Orders meeting mandatory quality rules")
@dp.expect_or_drop("has_event_identity", "event_id IS NOT NULL AND order_id IS NOT NULL")
@dp.expect_or_drop("valid_event_time", "event_time IS NOT NULL")
@dp.expect_or_drop("non_negative_amount", "amount IS NOT NULL AND amount >= 0")
def silver_orders_valid():
    return spark.readStream.table("<catalog>.<schema>.gm_ch11_bronze_orders")
# COMMAND ----------
# MAGIC %md
# MAGIC ## 3. Fail an update for critical violations
# MAGIC
# MAGIC Use fail semantics only for critical invariants. A failed update requires an operational response; it should not be used for every ordinary data-quality issue.
# COMMAND ----------
@dp.table(name="gm_ch12_silver_orders_critical", comment="Fail-fast critical quality contract")
@dp.expect_or_fail("required_order_key", "order_id IS NOT NULL")
def silver_orders_critical():
    return spark.readStream.table("<catalog>.<schema>.gm_ch11_bronze_orders")
# COMMAND ----------
# MAGIC %md
# MAGIC ## 4. Quarantine pattern
# MAGIC
# MAGIC Define a separate output with the same deterministic validation predicates. The example is a pattern to adapt to the pipeline's supported dataset graph and source semantics.
# COMMAND ----------
# @dp.table(name="gm_ch12_orders_quarantine")
# def orders_quarantine():
#     source = spark.readStream.table("<catalog>.<schema>.gm_ch11_bronze_orders")
#     return source.filter(
#         F.col("event_id").isNull() | F.col("order_id").isNull() |
#         F.col("event_time").isNull() | F.col("amount").isNull() | (F.col("amount") < 0)
#     ).withColumn("rejection_reason", F.concat_ws(";",
#         F.when(F.col("event_id").isNull(), F.lit("missing_event_id")),
#         F.when(F.col("order_id").isNull(), F.lit("missing_order_id")),
#         F.when(F.col("event_time").isNull(), F.lit("missing_event_time")),
#         F.when(F.col("amount").isNull(), F.lit("missing_amount")),
#         F.when(F.col("amount") < 0, F.lit("negative_amount"))))
# COMMAND ----------
# MAGIC %md
# MAGIC ## 5. Expectations as measurable contracts
# MAGIC
# MAGIC A quality contract should define rule name and predicate, severity and action, business and technical owner, expected baseline and alert threshold, quarantine and remediation process, and change approval evidence.
# COMMAND ----------
# MAGIC %md
# MAGIC ## 6. Quality monitoring
# MAGIC
# MAGIC Review expectation metrics in the pipeline event log and update details. Track both the number and proportion of invalid rows. Monitor freshness, completeness, uniqueness, referential integrity and business reconciliation separately. A green pipeline is not proof of business data quality.
