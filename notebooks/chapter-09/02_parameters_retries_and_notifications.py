# Databricks notebook source
# MAGIC %md
# MAGIC # Chapter 9.2 — Parameters, Retries and Notifications
# MAGIC
# MAGIC Reliable orchestration requires explicit inputs, safe retries and actionable observability. This notebook demonstrates notebook widgets, task values, validation and operational patterns.

# COMMAND ----------

# MAGIC %md
# MAGIC ## 1. Read and validate job parameters
# MAGIC
# MAGIC Job parameters are supplied to a notebook task as base parameters. Widgets expose these values inside the notebook. Use defaults that are safe for interactive development, and validate them before reading or writing data.

# COMMAND ----------

# Create widgets once per notebook execution. If a widget already exists in an interactive session,
# remove it before recreating it to avoid duplicate-widget errors.
for widget_name in ("run_date", "environment", "source_system"):
    try:
        dbutils.widgets.remove(widget_name)
    except Exception:
        pass

dbutils.widgets.text("run_date", "", "Business date (YYYY-MM-DD)")
dbutils.widgets.dropdown("environment", "dev", ["dev", "test", "prod"], "Environment")
dbutils.widgets.text("source_system", "globalmart", "Source system")

run_date = dbutils.widgets.get("run_date").strip()
environment = dbutils.widgets.get("environment").strip().lower()
source_system = dbutils.widgets.get("source_system").strip()

if environment not in {"dev", "test", "prod"}:
    raise ValueError(f"Unsupported environment: {environment}")

if not source_system:
    raise ValueError("source_system must not be empty")

if run_date:
    from datetime import date
    try:
        date.fromisoformat(run_date)
    except ValueError as exc:
        raise ValueError("run_date must use YYYY-MM-DD format") from exc

print({
    "run_date": run_date or "not supplied",
    "environment": environment,
    "source_system": source_system,
})

# COMMAND ----------

# MAGIC %md
# MAGIC ## 2. Use task values for small control-plane outputs
# MAGIC
# MAGIC A task can publish a small value for downstream tasks. Use task values for metadata such as a batch identifier, row count or validation status—not for transporting datasets. Data belongs in governed tables or storage.

# COMMAND ----------

# Example producer task: publish metadata after a successful write.
# Uncomment in a task configured as a producer.
#
# dbutils.jobs.taskValues.set(key="batch_id", value="globalmart-2026-12-04")
# dbutils.jobs.taskValues.set(key="bronze_rows", value=125000)

# Example consumer task:
# batch_id = dbutils.jobs.taskValues.get(
#     taskKey="bronze_ingestion",
#     key="batch_id",
#     default="",
#     debugValue=""
# )
# if not batch_id:
#     raise ValueError("Required upstream task value 'batch_id' was not supplied")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 3. Dynamic value references
# MAGIC
# MAGIC Databricks job definitions support dynamic value references in supported fields. Common examples include:
# MAGIC
# MAGIC - `{{job.id}}` — job identifier.
# MAGIC - `{{job.run_id}}` — current run identifier.
# MAGIC - `{{job.start_time.iso_datetime}}` — run start timestamp.
# MAGIC - `{{tasks.<task_key>.values.<key>}}` — a value published by an upstream task.
# MAGIC
# MAGIC Use the exact supported reference syntax for the target field and Jobs API version. Do not assume that a reference is available in every task field.

# COMMAND ----------

# MAGIC %md
# MAGIC ## 4. Retry policy: retry transient failures, not bad data
# MAGIC
# MAGIC Retries are useful for temporary infrastructure or service failures. They are not a substitute for validation, schema compatibility or correcting a deterministic code defect.
# MAGIC
# MAGIC | Failure class | Recommended response |
# MAGIC |---|---|
# MAGIC | Temporary network/service interruption | Bounded retry with backoff |
# MAGIC | Compute startup or transient capacity issue | Retry within a defined timeout |
# MAGIC | Invalid schema or malformed required data | Fail fast; quarantine or fix upstream |
# MAGIC | Permission denied | Fail fast and alert the platform owner |
# MAGIC | Duplicate write after partial completion | Make the write idempotent, then retry safely |
# MAGIC
# MAGIC Configure task-level `max_retries`, `min_retry_interval_millis`, `retry_on_timeout` and `timeout_seconds` in the Job definition where supported.

# COMMAND ----------

# MAGIC %md
# MAGIC ## 5. Idempotent write pattern
# MAGIC
# MAGIC A task may complete a write and then fail before reporting success. The retry must not create duplicate business records. Delta MERGE with a stable business key and source ordering is one common pattern; see Chapter 7 for a fuller CDC implementation.
# MAGIC
# MAGIC The following is a template. Replace the source and target with governed tables in your environment.

# COMMAND ----------

# from delta.tables import DeltaTable
#
# source_df = spark.table("globalmart_silver.orders_incremental")
# target_name = "globalmart_gold.orders"
#
# if spark.catalog.tableExists(target_name):
#     target = DeltaTable.forName(spark, target_name)
#     (target.alias("t")
#         .merge(source_df.alias("s"), "t.order_id = s.order_id")
#         .whenMatchedUpdateAll()
#         .whenNotMatchedInsertAll()
#         .execute())
# else:
#     (source_df.write
#         .format("delta")
#         .mode("overwrite")
#         .saveAsTable(target_name))

# COMMAND ----------

# MAGIC %md
# MAGIC ## 6. Notifications and operational ownership
# MAGIC
# MAGIC Configure job notifications for failure, duration thresholds and other supported events. Send alerts to an owned team channel or on-call distribution list. A useful alert includes:
# MAGIC
# MAGIC - Job name and run identifier.
# MAGIC - Failed task and concise error summary.
# MAGIC - Environment and business date.
# MAGIC - Link to the run details.
# MAGIC - Expected business impact and escalation owner.
# MAGIC
# MAGIC Avoid sending sensitive row-level data or credentials in notification text. Use notification destinations approved by your organisation.

# COMMAND ----------

# MAGIC %md
# MAGIC ## 7. Monitoring and troubleshooting
# MAGIC
# MAGIC Start with the Workflows run page:
# MAGIC
# MAGIC 1. Identify the first failed task in the DAG.
# MAGIC 2. Inspect task output, driver logs and relevant Spark UI stages.
# MAGIC 3. Check input availability, schema changes, permissions and compute events.
# MAGIC 4. Compare the run parameters and code version with the previous successful run.
# MAGIC 5. Rerun only after understanding whether upstream side effects are safe.
# MAGIC
# MAGIC Some workspaces expose system tables for job and task run history, including tables under `system.lakeflow`. Availability, schema and retention depend on workspace configuration and platform version. Discover the available tables before building monitoring queries.

# COMMAND ----------

# MAGIC %sql
# MAGIC -- Discovery example; run only if the system schema is available to your account.
# MAGIC SHOW TABLES IN system.lakeflow;

# COMMAND ----------

# MAGIC %md
# MAGIC ## 8. Production reliability checklist
# MAGIC
# MAGIC - [ ] Parameters are validated and recorded with the run.
# MAGIC - [ ] Task values carry only small metadata.
# MAGIC - [ ] Writes are idempotent or have a documented recovery procedure.
# MAGIC - [ ] Retries are bounded and target transient failures.
# MAGIC - [ ] Timeouts prevent unbounded resource consumption.
# MAGIC - [ ] Concurrency controls protect shared targets and source systems.
# MAGIC - [ ] Failure alerts have an owner and run link.
# MAGIC - [ ] Monitoring accounts for skipped, cancelled and retried tasks.
# MAGIC - [ ] Secrets are referenced through approved secret-management mechanisms.
