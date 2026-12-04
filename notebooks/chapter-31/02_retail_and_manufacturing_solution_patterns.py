# Databricks notebook source
# MAGIC %md
# MAGIC # 31.2 — Retail and Manufacturing Solution Patterns
# MAGIC
# MAGIC This notebook develops two practical patterns: retail demand and inventory analytics, and manufacturing equipment telemetry with maintenance signals. All records are synthetic.

# COMMAND ----------

from pyspark.sql import functions as F
from pyspark.sql.window import Window

# 1. Retail: daily product/store sales and inventory.
retail_rows = [
    ("2026-11-01", "SKU-100", "STORE-01", 42, 18),
    ("2026-11-02", "SKU-100", "STORE-01", 51, 16),
    ("2026-11-03", "SKU-100", "STORE-01", 47, 13),
    ("2026-11-04", "SKU-100", "STORE-01", 63, 10),
    ("2026-11-05", "SKU-100", "STORE-01", 58, 8),
    ("2026-11-06", "SKU-100", "STORE-01", 70, 5),
    ("2026-11-07", "SKU-100", "STORE-01", 66, 3),
    ("2026-11-01", "SKU-200", "STORE-01", 15, 40),
    ("2026-11-02", "SKU-200", "STORE-01", 18, 36),
    ("2026-11-03", "SKU-200", "STORE-01", 17, 31),
    ("2026-11-04", "SKU-200", "STORE-01", 20, 29),
    ("2026-11-05", "SKU-200", "STORE-01", 23, 25),
]
sales = (spark.createDataFrame(
    retail_rows,
    "sales_date string, sku string, store_id string, units_sold int, on_hand_units int"
).withColumn("sales_date", F.to_date("sales_date")))
display(sales.orderBy("sku", "sales_date"))

# COMMAND ----------

# 2. Rolling demand baseline and stock cover proxy.
w = Window.partitionBy("sku", "store_id").orderBy("sales_date").rowsBetween(-2, 0)
demand = (sales
    .withColumn("rolling_3day_avg", F.avg("units_sold").over(w))
    .withColumn("estimated_days_of_cover",
        F.when(F.col("rolling_3day_avg") > 0, F.col("on_hand_units") / F.col("rolling_3day_avg")))
    .withColumn("replenishment_attention",
        F.when(F.col("estimated_days_of_cover") < 1.5, "URGENT")
         .when(F.col("estimated_days_of_cover") < 3, "REVIEW")
         .otherwise("NORMAL")))
display(demand.orderBy("sku", "sales_date"))

# COMMAND ----------

# 3. Retail data quality checks.
retail_quality = (sales
    .withColumn("valid_units", F.col("units_sold") >= 0)
    .withColumn("valid_inventory", F.col("on_hand_units") >= 0)
    .withColumn("valid_keys", F.col("sku").isNotNull() & F.col("store_id").isNotNull())
)
display(retail_quality.filter(~(F.col("valid_units") & F.col("valid_inventory") & F.col("valid_keys"))))

# COMMAND ----------

# 4. Manufacturing: synthetic equipment telemetry.
telemetry_rows = [
    ("MACHINE-01", "2026-11-01T08:00:00", 68.0, 2.1, 0.12),
    ("MACHINE-01", "2026-11-01T08:05:00", 70.0, 2.2, 0.13),
    ("MACHINE-01", "2026-11-01T08:10:00", 74.0, 2.4, 0.16),
    ("MACHINE-01", "2026-11-01T08:15:00", 81.0, 2.9, 0.21),
    ("MACHINE-01", "2026-11-01T08:20:00", 89.0, 3.5, 0.29),
    ("MACHINE-02", "2026-11-01T08:00:00", 62.0, 1.8, 0.09),
    ("MACHINE-02", "2026-11-01T08:05:00", 63.0, 1.9, 0.10),
    ("MACHINE-02", "2026-11-01T08:10:00", 64.0, 1.8, 0.09),
]
telemetry = (spark.createDataFrame(
    telemetry_rows,
    "asset_id string, event_time string, temperature_c double, vibration_mm_s double, current_a double"
).withColumn("event_time", F.to_timestamp("event_time")))
display(telemetry)

# COMMAND ----------

# 5. Rule-based condition indicators. Thresholds must be set by equipment engineers.
condition = (telemetry
    .withColumn("temperature_alert", F.col("temperature_c") >= 85)
    .withColumn("vibration_alert", F.col("vibration_mm_s") >= 3.2)
    .withColumn("condition_signal",
        F.when(F.col("temperature_alert") | F.col("vibration_alert"), "INSPECT")
         .otherwise("NORMAL"))
)
display(condition.orderBy("asset_id", "event_time"))

# COMMAND ----------

# 6. Aggregate equipment indicators for an operations dashboard.
asset_summary = (condition.groupBy("asset_id")
    .agg(
        F.max("temperature_c").alias("max_temperature_c"),
        F.max("vibration_mm_s").alias("max_vibration_mm_s"),
        F.sum(F.when(F.col("condition_signal") == "INSPECT", 1).otherwise(0)).alias("inspection_signal_count"),
        F.max("event_time").alias("last_event_time")
    ))
display(asset_summary)

# COMMAND ----------

# Design notes:
# - A rolling average is a simple baseline, not a validated forecasting model.
# - Sensor thresholds require engineering calibration, asset context and alert tuning.
# - Maintenance recommendations should include confidence, evidence and human review.
# - Production implementations need event-time handling, late data, deduplication,
#   source identity, telemetry retention and operational integration.
