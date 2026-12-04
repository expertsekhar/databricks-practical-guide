# Databricks notebook source
# MAGIC %md
# MAGIC # Chapter 11.2 — Schema Evolution and Rescued Data
# MAGIC
# MAGIC Upstream producers change. New optional fields appear, types drift and malformed values arrive. A robust ingestion design distinguishes an approved schema evolution from an unexpected or invalid payload.
# COMMAND ----------
from pyspark.sql import functions as F
from pyspark.sql.types import StructType, StructField, StringType, DoubleType, TimestampType, DecimalType

# A starting contract for the GlobalMart order feed.
base_schema = StructType([
    StructField("event_id", StringType(), True),
    StructField("order_id", StringType(), True),
    StructField("store_id", StringType(), True),
    StructField("event_time", TimestampType(), True),
    StructField("amount", DecimalType(18, 2), True),
])
source_path = "/Volumes/<catalog>/<schema>/<volume>/landing/globalmart/orders/"
schema_location = "/Volumes/<catalog>/<schema>/<volume>/autoloader-schema/orders-evolution/"
checkpoint_location = "/Volumes/<catalog>/<schema>/<volume>/checkpoints/orders-evolution/"
# COMMAND ----------
# MAGIC %md
# MAGIC ## 1. Schema hints
# MAGIC
# MAGIC Schema hints declare expected types for selected columns, especially when inference could choose an undesirable type. Hints do not replace source-contract validation.
# COMMAND ----------
# Example schema hints:
# evolving_stream = (
#     spark.readStream.format("cloudFiles")
#     .option("cloudFiles.format", "json")
#     .option("cloudFiles.schemaLocation", schema_location)
#     .option("cloudFiles.schemaHints", "amount DECIMAL(18,2), event_time TIMESTAMP")
#     .option("rescuedDataColumn", "_rescued_data")
#     .load(source_path)
# )
# COMMAND ----------
# MAGIC %md
# MAGIC ## 2. Schema evolution modes
# MAGIC
# MAGIC Common schema evolution modes include:
# MAGIC
# MAGIC - `addNewColumns`: accept new columns and update the stored schema; the stream can stop with a schema-change exception and must be restarted to use the new schema.
# MAGIC - `rescue`: keep unexpected fields in the rescued-data column rather than evolving the declared schema.
# MAGIC - `failOnNewColumns`: stop when new columns are detected.
# MAGIC - `none`: do not evolve the schema; unexpected fields can be rescued when a rescued-data column is configured.
# MAGIC
# MAGIC Defaults and supported modes can depend on whether the schema is inferred or provided, and on runtime version. Configure the mode explicitly and test the restart behaviour.
# COMMAND ----------
# Example: accept new columns, then allow the Databricks Workflow to restart the stream.
# add_columns_stream = (
#     spark.readStream.format("cloudFiles")
#     .option("cloudFiles.format", "json")
#     .option("cloudFiles.schemaLocation", schema_location)
#     .option("cloudFiles.schemaEvolutionMode", "addNewColumns")
#     .option("rescuedDataColumn", "_rescued_data")
#     .load(source_path)
# )
# COMMAND ----------
# MAGIC %md
# MAGIC ## 3. Rescued data
# MAGIC
# MAGIC The rescued-data column can retain data that does not fit the inferred or declared schema, such as unexpected fields or values that cannot be parsed as expected. It is a valuable diagnostic signal, not a permanent substitute for fixing producer contracts.
# COMMAND ----------
# Example monitoring query after landing records in Bronze:
# bronze = spark.table("<catalog>.<schema>.gm_ch11_bronze_orders")
# rescued_summary = (
#     bronze
#     .select(
#         F.count("*").alias("total_rows"),
#         F.sum(F.when(F.col("_rescued_data").isNotNull(), 1).otherwise(0)).alias("rescued_rows")
#     )
# )
# display(rescued_summary)
#
# Sample inspection:
# display(
#     bronze.filter(F.col("_rescued_data").isNotNull())
#     .select("_source_file", "_rescued_data")
#     .limit(100)
# )
# COMMAND ----------
# MAGIC %md
# MAGIC ## 4. Malformed records and corrupt input
# MAGIC
# MAGIC Define how malformed records are handled for the selected format and parser options. Depending on the source format and options, corrupt records may be captured in a corrupt-record column, rescued data, or handled through parser failure behaviour. Test malformed JSON, invalid timestamps, missing required fields and incompatible numeric values separately.
# COMMAND ----------
# Business validation after ingestion:
# bronze = spark.table("<catalog>.<schema>.gm_ch11_bronze_orders")
# invalid = bronze.filter(
#     F.col("event_id").isNull() |
#     F.col("order_id").isNull() |
#     F.col("event_time").isNull()
# )
# valid = bronze.join(invalid.select("event_id").distinct(), "event_id", "left_anti")
# COMMAND ----------
# MAGIC %md
# MAGIC ## 5. Schema-change operating procedure
# MAGIC
# MAGIC 1. Capture the failing run ID and schema-change exception.
# MAGIC 2. Inspect the new field and compare it with the source contract.
# MAGIC 3. Decide whether to accept, rescue or reject the change.
# MAGIC 4. Update schema hints, validation and downstream Silver/Gold contracts.
# MAGIC 5. Restart the stream using the same checkpoint when the change is compatible and the platform's recovery guidance allows it.
# MAGIC 6. Validate the first batches and monitor rescued-data volume.
# MAGIC
# MAGIC Do not delete the schema location or checkpoint as a routine response to a schema-change failure.
# COMMAND ----------
# MAGIC %md
# MAGIC ## 6. Type widening and compatibility
# MAGIC
# MAGIC Type widening can reduce failures when compatible types evolve, but it must be enabled only when supported by the table/runtime and approved by the data owner. A type change can affect downstream SQL, BI tools, constraints and consumers. Treat it as a contract change with tests and communication.
# COMMAND ----------
# MAGIC %md
# MAGIC ## 7. Review checklist
# MAGIC
# MAGIC - [ ] New fields have an owner and business meaning.
# MAGIC - [ ] Type hints are applied to sensitive fields.
# MAGIC - [ ] Schema evolution mode is explicit.
# MAGIC - [ ] Rescued data is monitored and periodically reviewed.
# MAGIC - [ ] Stream restart after schema evolution is understood.
# MAGIC - [ ] Downstream table contracts and consumers are tested.
