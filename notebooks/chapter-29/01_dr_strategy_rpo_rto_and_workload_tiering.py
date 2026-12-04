# Databricks notebook source
# MAGIC %md
# MAGIC # 29.1 — DR Strategy, RPO/RTO and Workload Tiering
# MAGIC
# MAGIC Begin with business impact, not a technology diagram. Recovery objectives must be agreed with product owners and tested against realistic dependencies.

# COMMAND ----------

from pyspark.sql import functions as F, Window

# Illustrative GlobalMart recovery objectives. These are planning examples,
# not vendor guarantees or contractual service levels.
workloads = [
    ("order_ingestion", "Tier 0", 5, 30, "Continuous order capture"),
    ("inventory_updates", "Tier 1", 15, 60, "Near-real-time stock visibility"),
    ("sales_gold", "Tier 1", 60, 120, "Executive and commercial reporting"),
    ("finance_reporting", "Tier 2", 240, 480, "Scheduled financial analytics"),
    ("experimentation", "Tier 3", 1440, 2880, "Can be reconstructed from source data"),
]
tiers = spark.createDataFrame(
    workloads,
    "workload string, recovery_tier string, rpo_minutes int, rto_minutes int, business_reason string"
)
display(tiers)

# COMMAND ----------

# RPO is the maximum tolerable data loss measured in time.
# RTO is the maximum tolerable time to restore the service.
# The following calculation translates elapsed replication lag into a
# simplified point-in-time loss estimate; actual recoverability depends on
# consistency, transaction boundaries and source-system replay capability.
replication_lag_minutes = 12
display(
    tiers.withColumn("replication_lag_minutes", F.lit(replication_lag_minutes))
         .withColumn("rpo_within_target", F.col("replication_lag_minutes") <= F.col("rpo_minutes"))
)

# COMMAND ----------

# Recovery time is a sequence of dependent activities, not just workspace startup.
recovery_steps = [
    ("Declare incident and assign roles", 10, "Incident commander"),
    ("Confirm primary is fenced", 10, "Platform operations"),
    ("Verify secondary replication and data", 15, "Data platform"),
    ("Promote secondary and activate compute", 20, "Cloud/platform operations"),
    ("Restore source and downstream connectivity", 20, "Integration team"),
    ("Run smoke tests and reconcile critical data", 25, "Product/data owners"),
]
steps = spark.createDataFrame(
    recovery_steps,
    "step string, estimated_minutes int, accountable_role string"
)
display(
    steps.withColumn("cumulative_minutes", F.sum("estimated_minutes").over(
        __import__("pyspark").sql.Window.orderBy(F.monotonically_increasing_id())
        .rowsBetween(__import__("pyspark").sql.Window.unboundedPreceding, 0)
    ))
)

# COMMAND ----------

# Build a dependency inventory. Add one row per production dependency.
dependencies = [
    ("Databricks workspace", "Control plane/workspace assets", "IaC or Managed DR", "High"),
    ("Unity Catalog metadata", "Governance and object definitions", "Managed DR or controlled redeployment", "High"),
    ("Managed table data", "Delta data files and transaction state", "Managed DR or supported data replication", "High"),
    ("External object storage", "Customer-managed source and target data", "Cloud-native replication/backup", "High"),
    ("Identity and groups", "Authentication and authorisation", "Account-level identity/SCIM process", "High"),
    ("Secrets and credentials", "External system access", "Secure re-provisioning/rotation", "High"),
    ("Ingestion sources", "Operational source feeds", "Source-native DR and replay", "High"),
    ("BI and application clients", "Consumer access paths", "DNS/configuration/endpoint switch", "Medium"),
    ("Monitoring and alerting", "Detection and coordination", "Independent-region monitoring", "High"),
]
dependency_df = spark.createDataFrame(
    dependencies,
    "dependency string, purpose string, recovery_method string, criticality string"
)
display(dependency_df)

# COMMAND ----------

# Simple architecture choice matrix.
strategies = [
    ("Backup and rebuild", "Higher", "Hours to days", "Lower", "Low"),
    ("Active-passive with scheduled sync", "Bounded by sync interval", "Hours", "Moderate", "Moderate"),
    ("Managed DR (eligible deployments)", "Continuous scheduled replication", "Minutes-level target described by product", "Managed service plus prerequisites", "Moderate"),
    ("Active-active", "Potentially very low", "Potentially lowest", "Highest", "Very high"),
]
display(spark.createDataFrame(
    strategies,
    "strategy string, indicative_rpo string, indicative_rto string, cost string, complexity string"
))

# COMMAND ----------

# Design review prompts:
# 1. What is the business cost of losing 5, 15, 60 or 240 minutes of data?
# 2. Can source events be replayed deterministically?
# 3. Which workloads must be recovered first, and which can remain unavailable?
# 4. Is the secondary region actually eligible for every required Databricks feature?
# 5. How will writes be fenced to prevent split-brain?
# 6. What evidence proves the agreed RPO and RTO were achieved?
