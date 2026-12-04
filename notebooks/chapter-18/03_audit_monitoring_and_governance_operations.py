# Databricks notebook source
# MAGIC %md
# MAGIC # Chapter 18.3 — Audit, Monitoring and Governance Operations
# MAGIC
# MAGIC Build an evidence-oriented operating model for data and AI governance, including inventories, control tests, audit events, incident response and management reporting.

# COMMAND ----------
from pyspark.sql import functions as F
from pyspark.sql import types as T

# COMMAND ----------
# MAGIC %md
# MAGIC ## 1. Maintain a model and agent inventory

# COMMAND ----------
inventory_rows = [
    ("MODEL-001","GlobalMart repeat-purchase classifier","ML","Customer Analytics","PRODUCTION","2026-10-01","ML Platform Owner"),
    ("AGENT-001","GlobalMart support assistant","GENAI_AGENT","Customer Operations","PILOT","2026-11-15","AI Product Owner"),
    ("MODEL-002","GlobalMart demand forecast","ML","Supply Chain","VALIDATION","2026-11-20","Supply Chain Analytics"),
]
inventory_schema = T.StructType([
    T.StructField("asset_id",T.StringType(),False),
    T.StructField("asset_name",T.StringType(),False),
    T.StructField("asset_type",T.StringType(),False),
    T.StructField("business_domain",T.StringType(),False),
    T.StructField("lifecycle_status",T.StringType(),False),
    T.StructField("last_review_date",T.StringType(),False),
    T.StructField("accountable_owner",T.StringType(),False),
])
ai_inventory = spark.createDataFrame(inventory_rows,inventory_schema)
display(ai_inventory)

# COMMAND ----------
# MAGIC %md
# MAGIC ## 2. Define a control evidence register

# COMMAND ----------
evidence_rows = [
    ("GOV-01","Use-case approval","AI-001","APPROVED","Risk committee record","2026-11-20"),
    ("GOV-02","Data access review","MODEL-001","PASSED","Unity Catalog grant review","2026-11-22"),
    ("GOV-03","Agent safety evaluation","AGENT-001","IN_PROGRESS","Red-team test report","2026-12-01"),
    ("GOV-04","Production rollback test","MODEL-002","NOT_STARTED","Release evidence",""),
]
evidence_schema = T.StructType([
    T.StructField("control_id",T.StringType(),False),
    T.StructField("control_name",T.StringType(),False),
    T.StructField("asset_id",T.StringType(),False),
    T.StructField("status",T.StringType(),False),
    T.StructField("evidence_reference",T.StringType(),False),
    T.StructField("last_tested",T.StringType(),True),
])
evidence = spark.createDataFrame(evidence_rows,evidence_schema)
display(evidence)

# COMMAND ----------
# MAGIC %md
# MAGIC ## 3. Audit log discovery
# MAGIC
# MAGIC Databricks audit/system-table availability and schemas depend on account configuration, cloud, region and permissions. Discover supported tables in your environment before building a production report.

# COMMAND ----------
# MAGIC %sql
# MAGIC -- Discovery templates; do not assume every workspace has identical system tables.
# MAGIC -- SHOW SCHEMAS IN system;
# MAGIC -- SHOW TABLES IN system.access;
# MAGIC -- SELECT * FROM system.access.audit LIMIT 20;
# MAGIC -- Apply approved time, identity and action filters.
# MAGIC -- Restrict audit-log access and preserve evidence according to retention policy.

# COMMAND ----------
# MAGIC %md
# MAGIC ## 4. Summarise control status

# COMMAND ----------
status_summary = evidence.groupBy("status").count().orderBy("status")
display(status_summary)

# COMMAND ----------
# MAGIC %md
# MAGIC ## 5. Governance incident workflow

# COMMAND ----------
incident_steps = [
    (1,"Detect","Alert, report or audit finding is received."),
    (2,"Triage","Assess severity, scope, affected assets and immediate risk."),
    (3,"Contain","Disable an endpoint, revoke a tool permission or restrict data access where appropriate."),
    (4,"Investigate","Preserve logs, traces, model/version details and relevant evidence."),
    (5,"Remediate","Correct the root cause, update controls and test the fix."),
    (6,"Notify","Follow applicable legal, contractual and internal notification requirements."),
    (7,"Review","Document lessons learned, owners and due dates; verify closure."),
]
display(spark.createDataFrame(incident_steps,["sequence","stage","activity"]))

# COMMAND ----------
# MAGIC %md
# MAGIC ## 6. Governance metrics

# COMMAND ----------
metrics = [
    ("inventory_coverage","Registered AI assets / discovered AI assets","AI Governance Lead"),
    ("risk_assessment_coverage","Assets with current risk assessment / in-scope assets","Risk Owner"),
    ("evaluation_pass_rate","Release evaluations meeting approved thresholds","Model Owner"),
    ("access_review_completion","Completed access reviews / scheduled reviews","Data Governance Lead"),
    ("overdue_remediation","Open findings beyond due date","Control Owner"),
    ("incident_response_time","Time from detection to containment","Security Operations"),
    ("evidence_completeness","Controls with current evidence / applicable controls","Assurance Lead"),
]
display(spark.createDataFrame(metrics,["metric","definition","accountable_owner"]))

# COMMAND ----------
# MAGIC %md
# MAGIC ## 7. Operating cadence
# MAGIC - Per release: risk, data, privacy, security and evaluation gate.
# MAGIC - Monthly: operational metrics, incidents, model/agent changes and overdue actions.
# MAGIC - Quarterly: access reviews, inventory attestation and risk reassessment.
# MAGIC - Annually or on material change: policy review, threat model and control effectiveness assessment.
# MAGIC - On incident: containment, evidence preservation, investigation and lessons learned.
# MAGIC
# MAGIC ## Key takeaways
# MAGIC Governance becomes actionable when controls have owners, evidence, review dates, metrics and an incident path. A policy without operational proof is not an assurance programme.
