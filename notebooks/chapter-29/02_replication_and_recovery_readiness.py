# Databricks notebook source
# MAGIC %md
# MAGIC # 29.2 — Replication and Recovery Readiness
# MAGIC
# MAGIC A standby region is useful only when its data, identity, networking, permissions, compute configuration and external dependencies are ready. This notebook builds a readiness inventory and illustrates data replication options without assuming a single account configuration.

# COMMAND ----------

from pyspark.sql import functions as F
from datetime import datetime, timezone

# 1. Readiness inventory. Replace status values with evidence from your environment.
readiness = [
    ("Secondary workspace exists", "Workspace ID and region recorded", "OPEN", "Platform"),
    ("Regional metastore ready", "Unity Catalog metastore and workspace assignment verified", "OPEN", "Data governance"),
    ("Cloud storage available", "Buckets, replication rules, encryption and access tested", "OPEN", "Cloud"),
    ("External locations registered", "Storage credentials and external locations verified", "OPEN", "Data platform"),
    ("Identities synchronised", "Users, groups and service principals present", "OPEN", "Identity"),
    ("Secrets provisioned", "Secondary credentials securely provisioned and rotated", "OPEN", "Security"),
    ("Network routes validated", "Private endpoints, DNS, firewall and egress tested", "OPEN", "Network"),
    ("Jobs and pipelines deployed", "IaC/CI-CD deployment and parameters validated", "OPEN", "Engineering"),
    ("Source systems recoverable", "Source replication, replay and checkpoint strategy tested", "OPEN", "Integration"),
    ("Consumers can switch", "BI, APIs, DNS and application configuration tested", "OPEN", "Applications"),
    ("Monitoring independent", "Alerts and runbooks available during primary outage", "OPEN", "SRE"),
]
readiness_df = spark.createDataFrame(
    readiness,
    "control string, evidence_required string, status string, owner string"
)
display(readiness_df)

# COMMAND ----------

# 2. Validate storage access using an approved non-sensitive test path.
# Configure a path that the current principal is authorised to inspect.
TEST_STORAGE_PATH = None  # e.g. "s3://company-dr-test/healthcheck/"

if TEST_STORAGE_PATH:
    try:
        display(dbutils.fs.ls(TEST_STORAGE_PATH))
        print("Storage path is accessible to this workspace identity.")
    except Exception as exc:
        print("Storage access check failed:", type(exc).__name__, str(exc)[:350])
else:
    print("Set TEST_STORAGE_PATH to a controlled, non-production validation path.")

# COMMAND ----------

# 3. Delta table inventory for recovery classification.
# This records metadata only; it does not copy data or guarantee recoverability.
CATALOG_NAME = "main"
SCHEMA_NAME = "gold"

try:
    tables = spark.sql(f"SHOW TABLES IN {CATALOG_NAME}.{SCHEMA_NAME}")
    display(tables)
except Exception as exc:
    print("Update catalog/schema and verify privileges:", type(exc).__name__, str(exc)[:350])

# COMMAND ----------

# 4. Inspect table definitions and history for a selected Delta table.
# History is useful for recovery planning but is not a backup catalogue.
TABLE_TO_INSPECT = None  # e.g. "main.gold.fact_sales"

if TABLE_TO_INSPECT:
    try:
        spark.sql(f"DESCRIBE DETAIL {TABLE_TO_INSPECT}").show(truncate=False)
        spark.sql(f"DESCRIBE HISTORY {TABLE_TO_INSPECT}").show(50, truncate=False)
    except Exception as exc:
        print("Table inspection failed:", type(exc).__name__, str(exc)[:350])
else:
    print("Set TABLE_TO_INSPECT to a table for metadata/history inspection.")

# COMMAND ----------

# 5. Example cross-region data protection choices.
# Choose based on table size, latency, consistency, cost, and recovery objectives.
replication_options = [
    ("Managed DR", "Supported Unity Catalog managed table data and metadata", "Check account eligibility, prerequisites and exclusions"),
    ("Cloud object replication", "Customer-managed object storage", "Coordinate Delta transaction consistency and metadata"),
    ("Delta Deep Clone / copy jobs", "Selected Delta tables", "Validate source/target locations, permissions, supported modes and freshness"),
    ("CI/CD co-deployment", "Code, jobs, configuration and infrastructure", "Keep secrets and region-specific settings out of source"),
    ("Source-native replay", "Events and upstream operational records", "Preserve offsets, idempotency and ordering semantics"),
]
display(spark.createDataFrame(
    replication_options,
    "method string, suitable_scope string, critical_validation string"
))

# COMMAND ----------

# 6. Recovery evidence record. Store evidence in a governed operations location.
evidence = {
    "captured_at_utc": datetime.now(timezone.utc).isoformat(),
    "primary_region": "REPLACE_PRIMARY_REGION",
    "secondary_region": "REPLACE_SECONDARY_REGION",
    "last_confirmed_replication_time_utc": "REPLACE_WITH_MEASURED_VALUE",
    "estimated_replication_lag_minutes": None,
    "catalogs_in_scope": [],
    "critical_tables_verified": [],
    "source_replay_position": {},
    "open_readiness_gaps": ["Complete inventory and attach test evidence"],
}
print(evidence)

# COMMAND ----------

# Guardrails:
# - Do not copy Unity Catalog managed storage by ad-hoc file sync while Delta is live.
# - Preserve transaction-log/data consistency and use documented replication mechanisms.
# - Keep encryption keys, credentials, network policies and identity configuration in scope.
# - Replication lag and backup age must be measured and alerted independently.
# - Protect backups from the same administrative credentials that control production.
