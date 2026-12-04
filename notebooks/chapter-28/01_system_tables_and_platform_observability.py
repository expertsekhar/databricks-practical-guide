# Databricks notebook source
# MAGIC %md
# MAGIC # 28.1 — System Tables and Platform Observability
# MAGIC
# MAGIC Use account-level operational telemetry to answer: what ran, what failed, how long did it take, and where should an operator investigate?
# MAGIC
# MAGIC System tables are account telemetry. They require appropriate Unity Catalog access and are commonly regional. Table availability and schemas differ by cloud, region and feature rollout.

# COMMAND ----------

from pyspark.sql import functions as F

# Inspect what is available before writing production monitoring queries.
# This avoids assuming that every account exposes every optional system table.
display(spark.sql("SHOW SCHEMAS IN system"))

# COMMAND ----------

# Discover the Lakeflow schema and its tables.
try:
    display(spark.sql("SHOW TABLES IN system.lakeflow"))
except Exception as exc:
    print("Lakeflow system schema is not available to this principal/workspace.")
    print("Check Unity Catalog permissions, region and account feature availability.")
    print(type(exc).__name__, str(exc)[:500])

# COMMAND ----------

# Job-run timeline: immutable time-sliced records.
# A long-running run can have multiple slices. Aggregate by run_id before
# computing run-level duration or outcomes.
job_runs_sql = """
SELECT
  workspace_id,
  job_id,
  run_id,
  MIN(period_start_time) AS run_started_at,
  MAX(period_end_time) AS run_ended_at,
  MAX(result_state) AS result_state,
  ROUND(
    (UNIX_TIMESTAMP(MAX(period_end_time)) -
     UNIX_TIMESTAMP(MIN(period_start_time))) / 60.0, 2
  ) AS duration_minutes
FROM system.lakeflow.job_run_timeline
WHERE period_start_time >= CURRENT_TIMESTAMP() - INTERVAL 14 DAYS
GROUP BY workspace_id, job_id, run_id
"""
try:
    job_runs = spark.sql(job_runs_sql)
    display(job_runs.orderBy(F.col("run_started_at").desc()))
except Exception as exc:
    print("Could not query job timeline. Inspect the current table schema and permissions.")
    print(type(exc).__name__, str(exc)[:500])

# COMMAND ----------

# Daily reliability trend. Exclude null outcomes from the denominator so
# incomplete/in-progress slices do not get misclassified as failures.
daily_reliability_sql = """
WITH run_level AS (
  SELECT
    workspace_id,
    run_id,
    MIN(period_start_time) AS started_at,
    MAX(result_state) AS result_state
  FROM system.lakeflow.job_run_timeline
  WHERE period_start_time >= CURRENT_TIMESTAMP() - INTERVAL 30 DAYS
  GROUP BY workspace_id, run_id
)
SELECT
  TO_DATE(started_at) AS run_date,
  COUNT(*) AS completed_runs,
  SUM(CASE WHEN result_state = 'SUCCEEDED' THEN 1 ELSE 0 END) AS succeeded,
  SUM(CASE WHEN result_state = 'FAILED' THEN 1 ELSE 0 END) AS failed,
  ROUND(
    100.0 * SUM(CASE WHEN result_state = 'SUCCEEDED' THEN 1 ELSE 0 END)
    / NULLIF(COUNT_IF(result_state IS NOT NULL), 0), 2
  ) AS success_rate_pct
FROM run_level
WHERE result_state IS NOT NULL
GROUP BY TO_DATE(started_at)
ORDER BY run_date
"""
try:
    display(spark.sql(daily_reliability_sql))
except Exception as exc:
    print("Adapt the query to the current job_run_timeline schema.")
    print(type(exc).__name__, str(exc)[:500])

# COMMAND ----------

# SQL query history can reveal expensive, failed or slow interactive workloads.
# The table is not a complete view of every Spark action on every compute type.
query_health_sql = """
SELECT
  workspace_id,
  statement_id,
  executed_by,
  execution_status,
  statement_type,
  start_time,
  end_time,
  ROUND(
    (UNIX_TIMESTAMP(end_time) - UNIX_TIMESTAMP(start_time)) / 1000.0, 2
  ) AS duration_seconds,
  error_message
FROM system.query.history
WHERE start_time >= CURRENT_TIMESTAMP() - INTERVAL 7 DAYS
ORDER BY start_time DESC
LIMIT 200
"""
try:
    display(spark.sql(query_health_sql))
except Exception as exc:
    print("Query history unavailable or schema differs. Inspect DESCRIBE TABLE system.query.history.")
    print(type(exc).__name__, str(exc)[:500])

# COMMAND ----------

# A safer discovery-first pattern for unfamiliar system tables.
# Keep the resulting metadata inside the governed workspace.
for table_name in ["system.lakeflow.job_run_timeline", "system.query.history"]:
    try:
        print(f"Schema for {table_name}")
        spark.sql(f"DESCRIBE TABLE {table_name}").show(100, truncate=False)
    except Exception as exc:
        print(f"Cannot describe {table_name}: {type(exc).__name__}: {str(exc)[:250]}")

# COMMAND ----------

# Operational interpretation:
# - A rising failure rate can indicate a bad release, dependency failure or source issue.
# - Longer duration with stable volume can indicate compute contention or query regression.
# - A missing run may mean schedule/trigger failure, permissions, region scope or telemetry delay.
# - System tables are historical; pair them with job notifications and live health checks.
