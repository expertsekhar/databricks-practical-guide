# Databricks notebook source
# MAGIC %md
# MAGIC # 28.3 — Spark Diagnostics, Telemetry and Incident Response
# MAGIC
# MAGIC Use a repeatable diagnostic sequence: establish impact, identify the affected workload, inspect execution evidence, isolate the cause, recover safely and document learning.

# COMMAND ----------

from pyspark.sql import functions as F
import json
from datetime import datetime, timezone

# 1. Create a deterministic workload with measurable stages.
orders = (
    spark.range(0, 500_000)
    .withColumn("customer_id", (F.col("id") % 25_000).cast("long"))
    .withColumn("order_value", ((F.col("id") % 500) + 1).cast("double"))
    .withColumn("order_date", F.date_sub(F.current_date(), (F.col("id") % 90).cast("int")))
)

customers = (
    spark.range(0, 25_000)
    .withColumnRenamed("id", "customer_id")
    .withColumn("segment", F.when(F.col("customer_id") % 4 == 0, "Enterprise").otherwise("Consumer"))
)

# COMMAND ----------

# 2. Compare execution plans and inspect the Spark UI.
joined = orders.join(customers, "customer_id")
aggregated = joined.groupBy("segment", "order_date").agg(
    F.count("*").alias("orders"),
    F.sum("order_value").alias("revenue")
)
aggregated.explain("formatted")
display(aggregated.limit(20))

# In the Spark UI, inspect:
# - SQL/DataFrame execution details and physical plan
# - Stage duration, task-duration distribution and failed tasks
# - Shuffle read/write, spill, skew and executor loss
# - Input/output sizes and parallelism
# Driver/executor logs and cluster event logs add context not present in query history.

# COMMAND ----------

# 3. Structured application logging with correlation identifiers.
# In production, send JSON logs to an approved sink with retention and access controls.
def emit_operational_event(event_type, workload, severity, details, correlation_id):
    event = {
        "event_time_utc": datetime.now(timezone.utc).isoformat(),
        "event_type": event_type,
        "workload": workload,
        "severity": severity,
        "correlation_id": correlation_id,
        "details": details,
    }
    print(json.dumps(event, default=str))

correlation_id = "globalmart-sales-daily-2026-12-04"
emit_operational_event(
    "quality_check_completed",
    "globalmart_sales_gold",
    "INFO",
    {"row_count": aggregated.count(), "status": "completed"},
    correlation_id,
)

# COMMAND ----------

# 4. Define service indicators and objectives.
# Example targets are illustrative and must be agreed with data-product owners.
slo_definitions = [
    ("sales_gold_freshness", "99% of daily windows updated within 60 minutes", "business-hours"),
    ("daily_sales_job_success", ">= 99.5% successful scheduled runs over 30 days", "30 days"),
    ("dashboard_query_latency", "p95 below 8 seconds for agreed query set", "rolling 7 days"),
    ("forecast_endpoint_availability", ">= 99.9% successful valid requests", "rolling 30 days"),
]
display(spark.createDataFrame(slo_definitions, ["sli", "illustrative_slo", "measurement_window"]))

# COMMAND ----------

# 5. Incident record template.
incident = {
    "incident_id": "INC-GM-001",
    "service": "GlobalMart Sales Data Product",
    "severity": "SEV-2 (illustrative)",
    "detected_at_utc": datetime.now(timezone.utc).isoformat(),
    "customer_impact": "Sales dashboard freshness objective missed",
    "symptoms": ["Gold table is stale", "Downstream dashboard displays prior business date"],
    "evidence_to_collect": [
        "Latest successful job and task run IDs",
        "Pipeline event-log errors and expectation metrics",
        "Source arrival time and input row counts",
        "Spark stage failures, shuffle spill and executor logs",
        "Recent code/configuration/permission changes",
    ],
    "mitigation": "Pause downstream publication; validate source completeness; rerun idempotent pipeline after root cause is understood",
    "recovery_validation": [
        "Gold freshness within objective",
        "Row counts reconcile with source control totals",
        "Data-quality expectations pass",
        "Dashboard refresh verified by business owner",
    ],
    "follow_up": ["Add regression test", "Tune alert threshold", "Update runbook"],
}
print(json.dumps(incident, indent=2))

# COMMAND ----------

# 6. Incident response checklist.
# 1) Detect and acknowledge; assign incident commander and technical lead.
# 2) Scope affected data products, consumers, regions and time window.
# 3) Preserve evidence; avoid destructive retries or manual table edits.
# 4) Mitigate with a reversible action and communicate expected recovery.
# 5) Validate data correctness, freshness and downstream consumption.
# 6) Close only after owner confirmation; publish a blameless postmortem.
# 7) Track corrective actions to completion and review recurrence.

# COMMAND ----------

# 7. Production guardrails:
# - Never log credentials, tokens, raw sensitive records or unredacted prompts.
# - Use correlation IDs across job, pipeline, application and serving telemetry.
# - Keep alert payloads minimal; link to governed diagnostic views.
# - Set retention, access and regional handling policies for logs and traces.
# - Monitor telemetry pipeline health too: missing telemetry is itself an alert condition.
