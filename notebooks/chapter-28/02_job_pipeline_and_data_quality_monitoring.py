# Databricks notebook source
# MAGIC %md
# MAGIC # 28.2 — Job, Pipeline and Data-Quality Monitoring
# MAGIC
# MAGIC Build operational indicators that connect successful execution to usable, trustworthy data. A green job is not sufficient if its output is stale, incomplete or violates quality expectations.

# COMMAND ----------

from pyspark.sql import functions as F

# 1. Job outcomes over time.
# The job timeline is time-sliced; collapse slices to a run before counting.
try:
    runs = spark.sql("""
      SELECT
        workspace_id, job_id, run_id,
        MIN(period_start_time) AS started_at,
        MAX(period_end_time) AS ended_at,
        MAX(result_state) AS result_state
      FROM system.lakeflow.job_run_timeline
      WHERE period_start_time >= CURRENT_TIMESTAMP() - INTERVAL 30 DAYS
      GROUP BY workspace_id, job_id, run_id
    """)
    display(
        runs.groupBy(F.to_date("started_at").alias("run_date"), "result_state")
            .agg(F.countDistinct("run_id").alias("runs"))
            .orderBy("run_date", "result_state")
    )
except Exception as exc:
    print("Job telemetry query needs account-specific schema/permission validation:", str(exc)[:400])

# COMMAND ----------

# 2. Pipeline event log discovery.
# Recommended cross-pipeline system table is Beta in current documentation.
# A per-pipeline event log is an alternative. Do not assume event JSON keys
# are identical across all event types or runtime versions.
try:
    spark.sql("DESCRIBE TABLE system.lakeflow.pipeline_events").show(100, truncate=False)
    pipeline_events = spark.table("system.lakeflow.pipeline_events")
    display(pipeline_events.orderBy(F.col("timestamp").desc()).limit(100))
except Exception as exc:
    print("Cross-pipeline events table is unavailable or not entitled.")
    print("Use the pipeline UI or query the event log for the individual pipeline.")
    print(type(exc).__name__, str(exc)[:400])

# COMMAND ----------

# 3. Inspect a pipeline's event log when its name/path is known.
# Replace this placeholder with the event-log table/path configured for your pipeline.
PIPELINE_EVENT_LOG_TABLE = None  # e.g. "ops_monitoring.pipeline_event_log"

if PIPELINE_EVENT_LOG_TABLE:
    display(spark.table(PIPELINE_EVENT_LOG_TABLE).orderBy(F.col("timestamp").desc()).limit(100))
else:
    print("Set PIPELINE_EVENT_LOG_TABLE after identifying the pipeline event-log location.")

# COMMAND ----------

# 4. Data freshness monitor for GlobalMart Gold tables.
# This pattern assumes an ingestion/update timestamp is maintained by the data product.
# Replace table and timestamp names with your actual contract.
freshness_targets = [
    {"table": "main.gold.fact_sales", "timestamp_column": "last_updated_at", "max_age_hours": 4},
    {"table": "main.gold.dim_customer", "timestamp_column": "last_updated_at", "max_age_hours": 24},
]

freshness_results = []
for target in freshness_targets:
    try:
        table_df = spark.table(target["table"])
        latest = table_df.agg(F.max(F.col(target["timestamp_column"])).alias("latest")).first()["latest"]
        age_hours = None if latest is None else (
            spark.sql(f"SELECT (unix_timestamp(current_timestamp()) - unix_timestamp(timestamp'{latest}'))/3600 AS h")
                 .first()["h"]
        )
        freshness_results.append((target["table"], str(latest), age_hours,
                                  "NO_DATA" if latest is None else
                                  ("BREACH" if age_hours > target["max_age_hours"] else "OK")))
    except Exception as exc:
        freshness_results.append((target["table"], None, None, f"CHECK_CONFIG: {str(exc)[:180]}"))

freshness_df = spark.createDataFrame(
    freshness_results,
    "table_name string, latest_timestamp string, age_hours double, status string"
)
display(freshness_df)

# COMMAND ----------

# 5. Reusable volume and null-rate quality profile for a critical dataset.
# For large tables, compute incrementally or use sampled/partition-scoped checks.
def profile_quality(table_name: str, required_columns: list[str]):
    df = spark.table(table_name)
    expressions = [F.count(F.lit(1)).alias("row_count")]
    expressions.extend(
        F.sum(F.when(F.col(c).isNull(), 1).otherwise(0)).alias(f"{c}_nulls")
        for c in required_columns
    )
    return df.agg(*expressions)

try:
    display(profile_quality("main.gold.fact_sales", ["order_id", "customer_id", "order_date", "net_amount"]))
except Exception as exc:
    print("Update the Gold table and required columns for your workspace:", str(exc)[:350])

# COMMAND ----------

# 6. Turn measurements into actionable alert conditions.
# This cell demonstrates evaluation only; connect to an approved notification
# channel (for example, job notifications or an enterprise incident platform).
def evaluate_freshness(row):
    return row.status != "OK"

breaches = [r for r in freshness_df.collect() if evaluate_freshness(r)]
if breaches:
    print("Freshness breaches/configuration issues:")
    for breach in breaches:
        print(breach.asDict())
else:
    print("All configured freshness checks passed.")

# COMMAND ----------

# Operating principle:
# Every alert needs an owner, severity, runbook, deduplication key and recovery condition.
# Avoid paging on every raw event; alert on business-impacting symptoms and SLO burn.
