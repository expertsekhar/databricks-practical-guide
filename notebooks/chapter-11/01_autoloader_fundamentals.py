# Databricks notebook source
# MAGIC %md
# MAGIC # Chapter 11.1 — Auto Loader Fundamentals
# MAGIC
# MAGIC Databricks Auto Loader incrementally processes new files arriving in cloud object storage using the cloudFiles source. It tracks discovered files in a checkpoint and can scale file discovery without requiring a full directory listing for every micro-batch.
# COMMAND ----------
from pyspark.sql import functions as F
from pyspark.sql.types import StructType, StructField, StringType, DoubleType, TimestampType

# Example GlobalMart order event schema. Adapt to the source contract.
order_schema = StructType([
    StructField("event_id", StringType(), True),
    StructField("order_id", StringType(), True),
    StructField("store_id", StringType(), True),
    StructField("customer_id", StringType(), True),
    StructField("event_time", TimestampType(), True),
    StructField("amount", DoubleType(), True),
])
# COMMAND ----------
# MAGIC %md
# MAGIC ## 1. Required locations
# MAGIC
# MAGIC Keep these locations separate:
# MAGIC
# MAGIC - Source path: files delivered by the upstream system.
# MAGIC - Schema location: Auto Loader's persisted schema and evolution state.
# MAGIC - Checkpoint location: streaming progress and recovery state.
# MAGIC - Target: the Bronze Delta table.
# COMMAND ----------
source_path = "/Volumes/<catalog>/<schema>/<volume>/landing/globalmart/orders/"
schema_location = "/Volumes/<catalog>/<schema>/<volume>/autoloader-schema/orders/"
checkpoint_location = "/Volumes/<catalog>/<schema>/<volume>/checkpoints/orders-bronze/"
target_table = "<catalog>.<schema>.gm_ch11_bronze_orders"
# COMMAND ----------
# MAGIC %md
# MAGIC ## 2. Basic Auto Loader query
# MAGIC
# MAGIC The following example uses an explicit schema. Explicit schemas make the ingestion contract clear. Add a rescued-data column to retain unexpected fields rather than silently discarding them.
# COMMAND ----------
# orders_stream = (
#     spark.readStream
#     .format("cloudFiles")
#     .option("cloudFiles.format", "json")
#     .option("cloudFiles.schemaLocation", schema_location)
#     .option("rescuedDataColumn", "_rescued_data")
#     .schema(order_schema)
#     .load(source_path)
# )
#
# bronze_stream = (
#     orders_stream
#     .withColumn("_ingested_at", F.current_timestamp())
#     .withColumn("_source_file", F.input_file_name())
#     .withColumn("_source_system", F.lit("globalmart_pos"))
# )
#
# query = (
#     bronze_stream.writeStream
#     .format("delta")
#     .outputMode("append")
#     .option("checkpointLocation", checkpoint_location)
#     .trigger(availableNow=True)
#     .toTable(target_table)
# )
# COMMAND ----------
# MAGIC %md
# MAGIC ## 3. Schema inference
# MAGIC
# MAGIC Auto Loader can infer a schema and persist it in schemaLocation. Inference is useful when source schemas are not fully specified, but production ingestion should still have an explicit contract and review process for changes.
# COMMAND ----------
# Inference example. Do not use this and the explicit-schema example against
# the same schemaLocation unless the change is intentional and compatible.
#
# inferred_stream = (
#     spark.readStream
#     .format("cloudFiles")
#     .option("cloudFiles.format", "json")
#     .option("cloudFiles.schemaLocation", schema_location)
#     .option("cloudFiles.inferColumnTypes", "true")
#     .load(source_path)
# )
# COMMAND ----------
# MAGIC %md
# MAGIC ## 4. Directory listing and file notification modes
# MAGIC
# MAGIC Auto Loader supports different file discovery strategies:
# MAGIC
# MAGIC - **Directory listing:** discovers files by listing the source directory. It is straightforward to start with and requires fewer cloud event components.
# MAGIC - **File notification / event-based discovery:** uses cloud storage events and queue/notification infrastructure to discover files efficiently at scale. Setup and permissions differ by cloud provider.
# MAGIC
# MAGIC The notification configuration below is illustrative. Confirm the recommended event mode for your cloud and runtime; Databricks-managed file events may be available in some environments.
# COMMAND ----------
# Example notification-mode option where configured and supported:
# notification_stream = (
#     spark.readStream
#     .format("cloudFiles")
#     .option("cloudFiles.format", "json")
#     .option("cloudFiles.schemaLocation", schema_location)
#     .option("cloudFiles.useNotifications", "true")
#     .schema(order_schema)
#     .load(source_path)
# )
# COMMAND ----------
# MAGIC %md
# MAGIC ## 5. File formats and ingestion controls
# MAGIC
# MAGIC Auto Loader supports common cloud file formats such as JSON, CSV, Avro, Parquet, ORC and text, subject to runtime and option constraints. Set format-specific options deliberately. For CSV, define header and delimiter behaviour; for JSON, define multiline behaviour only when the producer's file contract requires it.
# COMMAND ----------
# Example CSV reader options:
# csv_stream = (
#     spark.readStream
#     .format("cloudFiles")
#     .option("cloudFiles.format", "csv")
#     .option("cloudFiles.schemaLocation", "/Volumes/<catalog>/<schema>/<volume>/autoloader-schema/customers/")
#     .option("header", "true")
#     .option("cloudFiles.inferColumnTypes", "true")
#     .load("/Volumes/<catalog>/<schema>/<volume>/landing/globalmart/customers/")
# )
# COMMAND ----------
# MAGIC %md
# MAGIC ## 6. Operational behaviour
# MAGIC
# MAGIC - Use a unique checkpoint for each independent stream.
# MAGIC - Do not move or rewrite files in the landing path after ingestion unless the source contract supports it.
# MAGIC - Define retention and archival for processed files.
# MAGIC - Set file size and rate limits based on source and compute capacity.
# MAGIC - Use availableNow for scheduled incremental processing where suitable.
# MAGIC - Monitor query progress, backlog, file counts and ingestion latency.
# MAGIC
# MAGIC Auto Loader's file tracking is checkpoint-backed. Deleting the checkpoint can cause files to be rediscovered and reprocessed; plan replay and target idempotency before resetting it.
# COMMAND ----------
# MAGIC %md
# MAGIC ## 7. Design checklist
# MAGIC
# MAGIC - [ ] Source, schema and checkpoint paths are separate.
# MAGIC - [ ] File format and parsing options match the producer contract.
# MAGIC - [ ] Schema inference or explicit schema strategy is documented.
# MAGIC - [ ] Rescued data is retained and monitored where appropriate.
# MAGIC - [ ] Discovery mode is selected based on volume and infrastructure.
# MAGIC - [ ] Cloud permissions follow least privilege.
# MAGIC - [ ] Replay and checkpoint reset procedures are documented.
