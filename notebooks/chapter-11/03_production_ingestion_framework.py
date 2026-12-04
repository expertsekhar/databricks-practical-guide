# Databricks notebook source
# MAGIC %md
# MAGIC # Chapter 11.3 — Production Multi-Source Ingestion Framework
# MAGIC
# MAGIC This notebook brings the chapter patterns together into a reusable design for GlobalMart feeds. Each source has its own schema state, checkpoint, target table and operational owner. The example is a template: configure the feed registry and cloud storage permissions before starting any stream.
# COMMAND ----------
from pyspark.sql import functions as F
from pyspark.sql.types import StructType, StructField, StringType, TimestampType, DecimalType

# Feed configuration is deliberately explicit. Keep environment-specific paths
# in deployment configuration rather than embedding secrets in notebooks.
feed_registry = {
    "orders": {
        "format": "json",
        "source_path": "/Volumes/<catalog>/<schema>/<volume>/landing/globalmart/orders/",
        "schema_location": "/Volumes/<catalog>/<schema>/<volume>/autoloader-schema/orders/",
        "checkpoint": "/Volumes/<catalog>/<schema>/<volume>/checkpoints/orders/",
        "target": "<catalog>.<schema>.gm_ch11_bronze_orders",
        "source_system": "globalmart_pos",
    },
    "customers": {
        "format": "json",
        "source_path": "/Volumes/<catalog>/<schema>/<volume>/landing/globalmart/customers/",
        "schema_location": "/Volumes/<catalog>/<schema>/<volume>/autoloader-schema/customers/",
        "checkpoint": "/Volumes/<catalog>/<schema>/<volume>/checkpoints/customers/",
        "target": "<catalog>.<schema>.gm_ch11_bronze_customers",
        "source_system": "globalmart_crm",
    },
}
# COMMAND ----------
# MAGIC %md
# MAGIC ## 1. Build a reusable stream
# MAGIC
# MAGIC The function below keeps the core ingestion logic consistent. It creates a distinct Auto Loader schema location and checkpoint for each feed. Extend it with feed-specific schemas, parser options, rescued-data monitoring and access checks.
# COMMAND ----------
def build_autoloader_stream(feed_name: str, config: dict):
    """Create an Auto Loader streaming DataFrame for a registered feed."""
    required_keys = {
        "format", "source_path", "schema_location",
        "checkpoint", "target", "source_system"
    }
    missing = required_keys - set(config)
    if missing:
        raise ValueError(f"Feed {feed_name} is missing configuration: {sorted(missing)}")

    return (
        spark.readStream
        .format("cloudFiles")
        .option("cloudFiles.format", config["format"])
        .option("cloudFiles.schemaLocation", config["schema_location"])
        .option("rescuedDataColumn", "_rescued_data")
        .load(config["source_path"])
        .withColumn("_ingested_at", F.current_timestamp())
        .withColumn("_source_file", F.input_file_name())
        .withColumn("_source_system", F.lit(config["source_system"]))
        .withColumn("_feed_name", F.lit(feed_name))
    )

# COMMAND ----------
# MAGIC %md
# MAGIC ## 2. Start a feed with availableNow
# MAGIC
# MAGIC availableNow processes files currently available and terminates. It is suitable for scheduled incremental ingestion when the source and runtime support it. Use a Databricks Workflow to orchestrate independent feed tasks and apply per-feed retries and notifications.
# COMMAND ----------
# Example execution for a single feed:
# feed_name = "orders"
# config = feed_registry[feed_name]
# feed_stream = build_autoloader_stream(feed_name, config)
#
# ingestion_query = (
#     feed_stream.writeStream
#     .format("delta")
#     .outputMode("append")
#     .option("checkpointLocation", config["checkpoint"])
#     .trigger(availableNow=True)
#     .toTable(config["target"])
# )
# COMMAND ----------
# MAGIC %md
# MAGIC ## 3. Separate source ingestion from business validation
# MAGIC
# MAGIC Bronze should preserve source evidence and ingestion metadata. Silver should apply required-field checks, standardisation, deduplication and business rules. Do not silently filter bad records in the ingestion layer without retaining an auditable reason.
# COMMAND ----------
# Example downstream validation pattern:
# bronze_orders = spark.table(feed_registry["orders"]["target"])
# valid_orders = bronze_orders.filter(
#     F.col("order_id").isNotNull() &
#     F.col("event_time").isNotNull()
# )
# rejected_orders = bronze_orders.filter(
#     F.col("order_id").isNull() |
#     F.col("event_time").isNull()
# )
#
# Write rejected records to a governed quarantine table with rejection reason,
# source file, ingestion timestamp and run identifier.
# COMMAND ----------
# MAGIC %md
# MAGIC ## 4. File sizing and throughput controls
# MAGIC
# MAGIC Tune ingestion rate based on source delivery patterns, file sizes, compute and downstream capacity. Auto Loader options such as maxFilesPerTrigger and maxBytesPerTrigger can help bound work per micro-batch where supported. Avoid setting both without understanding their interaction and the runtime's semantics.
# COMMAND ----------
# Example:
# # .option("cloudFiles.maxFilesPerTrigger", 500)
# # .option("cloudFiles.maxBytesPerTrigger", "5g")
# COMMAND ----------
# MAGIC %md
# MAGIC ## 5. Query monitoring
# MAGIC
# MAGIC After a query starts, inspect progress and status. In production, export relevant metrics to your monitoring platform and alert on sustained backlog or freshness breaches.
# COMMAND ----------
# Example:
# for active_query in spark.streams.active:
#     print("name:", active_query.name)
#     print("status:", active_query.status)
#     print("progress:", active_query.lastProgress)
# COMMAND ----------
# MAGIC %md
# MAGIC ## 6. Operational controls
# MAGIC
# MAGIC - Assign an owner to each source feed and schema contract.
# MAGIC - Alert on repeated failures, growing backlog and rescued-data spikes.
# MAGIC - Archive or lifecycle-manage processed source files according to audit needs.
# MAGIC - Protect schema and checkpoint locations with least privilege.
# MAGIC - Keep separate checkpoints for different source feeds and query identities.
# MAGIC - Use a controlled backfill process for historical reprocessing.
# MAGIC - Ensure downstream writes are idempotent before enabling automatic retries.
# COMMAND ----------
# MAGIC %md
# MAGIC ## 7. Production readiness checklist
# MAGIC
# MAGIC - [ ] Each feed has a source contract and owner.
# MAGIC - [ ] Each feed has separate schema and checkpoint locations.
# MAGIC - [ ] File discovery mode matches source scale and cloud setup.
# MAGIC - [ ] Schema changes and rescued data are observable.
# MAGIC - [ ] Bronze preserves ingestion metadata and source lineage.
# MAGIC - [ ] Silver handles validation, quarantine and deduplication.
# MAGIC - [ ] Throughput limits protect compute and downstream tables.
# MAGIC - [ ] Backfill, replay and checkpoint reset procedures are documented.
# MAGIC - [ ] Workflow notifications and monitoring are tested.
