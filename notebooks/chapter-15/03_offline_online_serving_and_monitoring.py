# Databricks notebook source
# MAGIC %md
# MAGIC # Chapter 15.3 — Offline/Online Serving and Feature Monitoring
# MAGIC
# MAGIC Explore how feature data moves from governed Delta storage to batch scoring or low-latency online inference, and implement operational checks for freshness and distribution changes.

# COMMAND ----------
from pyspark.sql import functions as F
from pyspark.sql import types as T

# COMMAND ----------
# MAGIC %md
# MAGIC ## 1. Offline feature table for batch scoring

# COMMAND ----------
features = spark.createDataFrame(
    [
        ("C001", 4, 390.0, 3),
        ("C002", 2, 110.0, 17),
        ("C003", 8, 920.0, 1),
    ],
    ["customer_id","orders_90d","spend_90d","days_since_last_order"]
)
display(features)

# COMMAND ----------
# MAGIC %md
# MAGIC ## 2. Batch scoring pattern
# MAGIC
# MAGIC Load a model version explicitly from the Unity Catalog Model Registry in production. This example uses a transparent illustrative score so that the feature pipeline can be studied independently of a model artifact.

# COMMAND ----------
scored = (
    features
    .withColumn(
        "repeat_purchase_score",
        F.least(
            F.lit(0.99),
            F.greatest(
                F.lit(0.01),
                F.lit(0.15) + F.col("orders_90d") * F.lit(0.06)
                + F.col("spend_90d") * F.lit(0.0003)
                - F.col("days_since_last_order") * F.lit(0.012)
            )
        )
    )
    .withColumn("scored_at", F.current_timestamp())
)
display(scored)

# COMMAND ----------
# MAGIC %md
# MAGIC ## 3. Feature freshness monitoring
# MAGIC
# MAGIC In production, record the latest event time, processing time, source watermark and pipeline run identifier for every feature refresh.

# COMMAND ----------
freshness_sample = spark.createDataFrame(
    [
        ("customer_orders","2025-03-01 08:00:00","2025-03-01 08:07:00"),
        ("customer_spend","2025-03-01 07:30:00","2025-03-01 08:07:00"),
    ],
    ["feature_group","max_source_event_ts","last_refresh_ts"]
).select(
    "feature_group",
    F.to_timestamp("max_source_event_ts").alias("max_source_event_ts"),
    F.to_timestamp("last_refresh_ts").alias("last_refresh_ts")
).withColumn(
    "event_to_refresh_lag_minutes",
    (F.col("last_refresh_ts").cast("long") - F.col("max_source_event_ts").cast("long")) / 60
)
display(freshness_sample)

# COMMAND ----------
# MAGIC %md
# MAGIC ## 4. Distribution and null monitoring

# COMMAND ----------
quality_metrics = features.agg(
    F.count("*").alias("rows"),
    F.sum(F.when(F.col("customer_id").isNull(), 1).otherwise(0)).alias("null_customer_keys"),
    F.avg("orders_90d").alias("mean_orders_90d"),
    F.stddev("orders_90d").alias("stddev_orders_90d"),
    F.min("spend_90d").alias("min_spend_90d"),
    F.max("spend_90d").alias("max_spend_90d"),
)
display(quality_metrics)

# COMMAND ----------
# MAGIC %md
# MAGIC ## 5. Offline versus online feature delivery
# MAGIC
# MAGIC | Concern | Offline | Online |
# MAGIC |---|---|---|
# MAGIC | Primary objective | Training, analytics, batch scoring | Low-latency serving |
# MAGIC | Typical storage | Governed Delta tables | Supported online store / feature-serving endpoint |
# MAGIC | Access pattern | Large scans and joins | Key-based lookups |
# MAGIC | Freshness | Scheduled or streaming refresh | Replication/synchronisation lag matters |
# MAGIC | Governance | Unity Catalog permissions and lineage | Endpoint identity, network and serving access |
# MAGIC
# MAGIC Online serving configuration varies by cloud, region, workspace entitlement and current product APIs. Validate supported online stores, synchronization mode, endpoint creation and access controls in the target environment. Do not assume a Delta table is automatically an online key-value store.

# COMMAND ----------
# MAGIC %md
# MAGIC ## 6. Production operating checklist
# MAGIC - Publish features with stable keys, types, units and documented semantics.
# MAGIC - Monitor null rate, valid ranges, freshness, volume and distribution drift.
# MAGIC - Alert on failed refreshes and online/offline replication lag.
# MAGIC - Version feature definitions and model artifacts together.
# MAGIC - Apply least-privilege permissions and classify sensitive attributes.
# MAGIC - Test training-serving parity using a fixed set of customer keys.
# MAGIC - Define retention, deletion and backfill procedures.
# MAGIC - Record feature lineage, source snapshot, model version and scoring timestamp.
# MAGIC
# MAGIC ## Key takeaways
# MAGIC Feature infrastructure is a production data product. Reliability requires observability, access governance, reproducibility and clear service-level objectives—not just a feature table.
