# Databricks notebook source
# MAGIC %md
# MAGIC # 29.3 — Failover, Failback and Business Continuity Exercise
# MAGIC
# MAGIC Run this as a tabletop or controlled DR rehearsal. It does not perform a real workspace failover. Real failover actions must follow the approved Databricks/cloud runbook and change-control process.

# COMMAND ----------

from datetime import datetime, timezone
import json

# 1. Declare a simulated regional outage.
scenario = {
    "exercise_id": "GLOBALMART-DR-EXERCISE-01",
    "scenario": "Primary cloud region unavailable",
    "declared_at_utc": datetime.now(timezone.utc).isoformat(),
    "incident_commander": "REPLACE_NAME",
    "technical_lead": "REPLACE_NAME",
    "business_owner": "REPLACE_NAME",
    "primary_region": "REPLACE_PRIMARY",
    "secondary_region": "REPLACE_SECONDARY",
    "target_rpo_minutes": 15,
    "target_rto_minutes": 60,
}
print(json.dumps(scenario, indent=2))

# COMMAND ----------

# 2. Enforce a single-writer recovery sequence.
# This is a procedural checklist, not an automated fencing implementation.
sequence = [
    (1, "Declare incident and freeze nonessential changes"),
    (2, "Confirm primary write paths are stopped or fenced"),
    (3, "Verify latest recoverable data and replication lag"),
    (4, "Confirm secondary workspace, metastore, storage and identity readiness"),
    (5, "Promote secondary using the approved managed or customer-run procedure"),
    (6, "Enable only Tier 0/Tier 1 workloads initially"),
    (7, "Restore source ingestion and consumer connectivity"),
    (8, "Run smoke tests and business reconciliation"),
    (9, "Communicate service restoration and remaining limitations"),
]
display(spark.createDataFrame(sequence, "sequence int, action string").orderBy("sequence"))

# COMMAND ----------

# 3. Smoke-test catalogue.
smoke_tests = [
    ("Authentication", "Approved operator can sign in using enterprise identity", "OPEN"),
    ("Unity Catalog", "Required catalogs, schemas, grants and external locations work", "OPEN"),
    ("Storage", "Read/write test on designated recovery path succeeds", "OPEN"),
    ("Critical tables", "Latest data and transaction consistency verified", "OPEN"),
    ("Jobs", "Critical job definitions, parameters and permissions are present", "OPEN"),
    ("Pipelines", "Required pipeline definitions and source access are ready", "OPEN"),
    ("Streaming", "Offsets/checkpoints and duplicate-handling strategy are validated", "OPEN"),
    ("SQL/BI", "Warehouse starts and business dashboard query succeeds", "OPEN"),
    ("Model serving", "Endpoint is available and representative inference succeeds", "OPEN"),
    ("Security", "Secrets, keys, ACLs and audit visibility pass review", "OPEN"),
    ("Monitoring", "Alerts, logs and escalation channels operate from DR", "OPEN"),
]
smoke_df = spark.createDataFrame(smoke_tests, "test string, acceptance_criteria string, status string")
display(smoke_df)

# COMMAND ----------

# 4. Business reconciliation example.
# Replace the source control totals with independently obtained business values.
expected = [( "orders", 125000 ), ( "sales_amount_minor_units", 987654321 )]
actual = [( "orders", 124980 ), ( "sales_amount_minor_units", 987600000 )]
expected_df = spark.createDataFrame(expected, "metric string, expected_value long")
actual_df = spark.createDataFrame(actual, "metric string, actual_value long")
reconciliation = (
    expected_df.join(actual_df, "metric", "full")
    .withColumn("difference", __import__("pyspark").sql.functions.col("actual_value") -
                              __import__("pyspark").sql.functions.col("expected_value"))
    .withColumn("status", __import__("pyspark").sql.functions.when(
        __import__("pyspark").sql.functions.col("difference") == 0, "MATCH"
    ).otherwise("INVESTIGATE"))
)
display(reconciliation)

# COMMAND ----------

# 5. Measure the exercise against the agreed objectives.
# Populate with actual observed timestamps from the exercise log.
declared_at = None
service_restored_at = None
last_recoverable_event_at = None
incident_start_at = None

if declared_at and service_restored_at:
    measured_rto_minutes = (service_restored_at - declared_at).total_seconds() / 60
    print("Measured RTO minutes:", measured_rto_minutes)
else:
    print("Record timezone-aware timestamps to calculate measured RTO.")

if incident_start_at and last_recoverable_event_at:
    measured_rpo_minutes = (incident_start_at - last_recoverable_event_at).total_seconds() / 60
    print("Measured RPO minutes:", measured_rpo_minutes)
else:
    print("Record outage and last recoverable event timestamps to calculate measured RPO.")

# COMMAND ----------

# 6. Failback is a separate change, not an automatic reverse of failover.
failback_steps = [
    "Stabilise the secondary as the sole active writer",
    "Repair and validate the original primary region",
    "Re-establish replication in the correct direction",
    "Confirm replication convergence and data consistency",
    "Schedule a controlled maintenance window and stakeholder communication",
    "Fence secondary writes before promoting the original primary",
    "Switch consumers and validate all critical workloads",
    "Resume normal replication and monitor for divergence",
]
for index, action in enumerate(failback_steps, start=1):
    print(f"{index}. {action}")

# COMMAND ----------

# 7. Post-exercise review.
review = {
    "rpo_target_met": "UNKNOWN",
    "rto_target_met": "UNKNOWN",
    "data_integrity_confirmed": "UNKNOWN",
    "business_signoff": "PENDING",
    "what_worked": [],
    "gaps_and_failure_modes": [],
    "corrective_actions": [
        {"action": "Complete readiness evidence", "owner": "Platform", "due_date": "REPLACE"},
        {"action": "Automate replication-lag alert", "owner": "Data Engineering", "due_date": "REPLACE"},
        {"action": "Repeat failover rehearsal", "owner": "SRE", "due_date": "REPLACE"},
    ],
}
print(json.dumps(review, indent=2))

# COMMAND ----------

# Never promote two writable regions simultaneously.
# If the primary's state is uncertain, maintain fencing and escalate rather than
# risking concurrent writes, divergent Delta transaction histories or duplicate events.
