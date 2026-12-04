# Databricks notebook source
# MAGIC %md
# MAGIC # 31.3 — Regulated Industries, Energy and Supply Chain
# MAGIC
# MAGIC Explore privacy-aware financial risk signals, healthcare operational analytics, renewable generation forecasting and shipment exception prioritisation. Examples use synthetic data and are not clinical, regulatory or financial advice.

# COMMAND ----------

from pyspark.sql import functions as F
from pyspark.sql.window import Window

# 1. Banking: synthetic transaction risk triage.
transactions = [
    ("TX-01", "CUST-A", 120.0, "IN_COUNTRY", 0, 1),
    ("TX-02", "CUST-B", 9800.0, "CROSS_BORDER", 1, 0),
    ("TX-03", "CUST-C", 240.0, "IN_COUNTRY", 0, 1),
    ("TX-04", "CUST-D", 7200.0, "CROSS_BORDER", 1, 1),
]
tx = spark.createDataFrame(
    transactions,
    "transaction_id string, customer_token string, amount double, channel string, new_device int, unusual_velocity int"
)
risk = (tx
    .withColumn("risk_points",
        F.when(F.col("amount") >= 5000, 2).otherwise(0)
        + F.when(F.col("channel") == "CROSS_BORDER", 1).otherwise(0)
        + F.col("new_device")
        + F.col("unusual_velocity"))
    .withColumn("review_priority",
        F.when(F.col("risk_points") >= 4, "HIGH")
         .when(F.col("risk_points") >= 2, "MEDIUM")
         .otherwise("LOW"))
)
display(risk)

# COMMAND ----------

# This is a transparent triage illustration, not a fraud model.
# Production controls: model validation, false-positive monitoring, explainability,
# customer-impact review, access controls and investigator decision logging.

# 2. Healthcare: operational capacity planning with aggregated synthetic counts.
capacity_rows = [
    ("2026-11-01", "Emergency", 82, 100),
    ("2026-11-02", "Emergency", 94, 100),
    ("2026-11-03", "Emergency", 103, 100),
    ("2026-11-01", "Outpatient", 210, 260),
    ("2026-11-02", "Outpatient", 245, 260),
    ("2026-11-03", "Outpatient", 252, 260),
]
capacity = spark.createDataFrame(
    capacity_rows,
    "service_date string, service_line string, demand_count int, planned_capacity int"
).withColumn("service_date", F.to_date("service_date"))
capacity = capacity.withColumn(
    "utilisation_fraction", F.col("demand_count") / F.col("planned_capacity")
).withColumn(
    "capacity_signal",
    F.when(F.col("utilisation_fraction") > 1, "OVER_CAPACITY")
     .when(F.col("utilisation_fraction") >= 0.9, "NEAR_CAPACITY")
     .otherwise("AVAILABLE")
)
display(capacity)

# COMMAND ----------

# Healthcare design guardrails:
# Use the minimum necessary data, aggregate where possible, enforce purpose-based
# access and retention, and require clinical governance for clinical decision support.
# Never use this operational example to diagnose, triage or recommend treatment.

# 3. Energy: synthetic renewable generation forecast error monitoring.
generation = [
    ("2026-11-01T09:00:00", "SITE-01", 82.0, 78.0),
    ("2026-11-01T10:00:00", "SITE-01", 95.0, 91.0),
    ("2026-11-01T11:00:00", "SITE-01", 110.0, 97.0),
    ("2026-11-01T12:00:00", "SITE-01", 118.0, 115.0),
    ("2026-11-01T09:00:00", "SITE-02", 61.0, 59.0),
    ("2026-11-01T10:00:00", "SITE-02", 68.0, 65.0),
]
gen = spark.createDataFrame(
    generation,
    "event_time string, site_id string, forecast_mw double, actual_mw double"
).withColumn("event_time", F.to_timestamp("event_time"))
gen = (gen
    .withColumn("absolute_error_mw", F.abs(F.col("actual_mw") - F.col("forecast_mw")))
    .withColumn("absolute_percentage_error",
        F.when(F.col("actual_mw") != 0,
            F.abs(F.col("actual_mw") - F.col("forecast_mw")) / F.abs(F.col("actual_mw")) * 100))
)
display(gen)

# COMMAND ----------

# 4. Logistics: shipment ETA and exception prioritisation.
shipments = [
    ("SHIP-01", "ROUTE-A", 35, 30, "STANDARD"),
    ("SHIP-02", "ROUTE-B", 95, 45, "EXPRESS"),
    ("SHIP-03", "ROUTE-A", 12, 25, "STANDARD"),
    ("SHIP-04", "ROUTE-C", 70, 50, "CRITICAL"),
]
ship = spark.createDataFrame(
    shipments,
    "shipment_id string, route_id string, predicted_delay_minutes int, tolerance_minutes int, service_class string"
)
ship = ship.withColumn(
    "exception_priority",
    F.when((F.col("predicted_delay_minutes") > F.col("tolerance_minutes")) &
           (F.col("service_class") == "CRITICAL"), "P1")
     .when(F.col("predicted_delay_minutes") > F.col("tolerance_minutes"), "P2")
     .otherwise("NORMAL")
)
display(ship)

# COMMAND ----------

# 5. Cross-industry monitoring metrics.
metrics = [
    ("Retail", "Stockout rate", "Share of store-SKU periods with zero sellable stock"),
    ("Manufacturing", "Unplanned downtime", "Unplanned equipment downtime / planned production time"),
    ("Banking", "Alert precision", "Confirmed relevant alerts / investigated alerts"),
    ("Healthcare", "Capacity utilisation", "Demand / staffed capacity by service line"),
    ("Energy", "Forecast error", "Forecast versus actual generation by horizon and site"),
    ("Logistics", "On-time delivery", "Shipments delivered within agreed service window"),
]
display(spark.createDataFrame(metrics, "industry string, metric string, definition string"))

# COMMAND ----------

# 6. Production checklist for regulated and operational use cases.
controls = [
    ("Purpose limitation", "Use data only for approved business purposes"),
    ("Data minimisation", "Avoid unnecessary identifiers and sensitive attributes"),
    ("Access governance", "Apply least privilege and audit every sensitive access path"),
    ("Model validation", "Validate accuracy, drift, bias, stability and limitations"),
    ("Human oversight", "Define when a qualified person must review or approve output"),
    ("Traceability", "Retain model/data versions, evidence and decision records"),
    ("Operational fallback", "Document safe manual or deterministic fallback procedures"),
]
display(spark.createDataFrame(controls, "control string, requirement string"))
