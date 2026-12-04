# Databricks notebook source
# MAGIC %md
# MAGIC # 30.1 — Requirements and Architecture Decision Framework
# MAGIC
# MAGIC Enterprise architecture starts by making business outcomes and constraints explicit. This notebook creates a lightweight architecture intake, workload classification and decision record for GlobalMart.

# COMMAND ----------

from pyspark.sql import functions as F

# 1. Business capability and workload inventory.
workloads = [
    ("Order ingestion", "Operational data integration", "Streaming", "Low latency", "Tier 0"),
    ("Daily finance close", "Finance analytics", "Batch", "Predictable completion window", "Tier 1"),
    ("Executive sales dashboard", "BI and analytics", "SQL/BI", "Interactive response", "Tier 1"),
    ("Demand forecasting", "Machine learning", "Batch inference", "Reproducibility and freshness", "Tier 2"),
    ("Customer support assistant", "GenAI application", "RAG/online inference", "Grounded answers and privacy", "Tier 1"),
    ("Supplier data exchange", "Data sharing", "Secure sharing", "Partner isolation and audit", "Tier 2"),
]
workload_df = spark.createDataFrame(
    workloads,
    "workload string, capability string, pattern string, primary_quality string, criticality string"
)
display(workload_df)

# COMMAND ----------

# 2. Quality attributes: set targets with business and engineering owners.
# Values below are examples, not Databricks or cloud-provider service guarantees.
quality_attributes = [
    ("Availability", "99.9% monthly for tier-1 consumer path", "SRE + product owner"),
    ("Freshness", "Sales Gold data within 30 minutes of source arrival", "Data product owner"),
    ("Latency", "Dashboard p95 below 5 seconds for agreed query set", "Analytics owner"),
    ("Recovery", "RPO 15 minutes / RTO 60 minutes for order data", "Business continuity owner"),
    ("Security", "Least privilege, encryption, auditable access", "Security"),
    ("Privacy", "Purpose limitation, minimisation, retention and deletion", "Privacy"),
    ("Scale", "Peak event volume and seasonal concurrency explicitly modelled", "Platform"),
    ("Cost", "Unit cost per successful data product refresh and inference request", "FinOps"),
]
display(spark.createDataFrame(
    quality_attributes,
    "attribute string, illustrative_target string, accountable_owner string"
))

# COMMAND ----------

# 3. Score candidate patterns against workload requirements.
# Scores are subjective workshop inputs from 1 (poor) to 5 (strong).
# They are not an automated architecture oracle.
options = [
    ("Scheduled batch", 4, 2, 5, 5, 5),
    ("Triggered incremental", 4, 3, 4, 4, 4),
    ("Continuous streaming", 5, 5, 3, 3, 3),
    ("Lakehouse Federation", 3, 3, 4, 4, 4),
]
option_df = spark.createDataFrame(
    options,
    "pattern string, freshness_fit int, latency_fit int, simplicity_fit int, governance_fit int, cost_fit int"
)
weights = {"freshness_fit": 0.25, "latency_fit": 0.25, "simplicity_fit": 0.20,
           "governance_fit": 0.15, "cost_fit": 0.15}
weighted = option_df.withColumn(
    "weighted_score",
    sum(F.col(k) * F.lit(v) for k, v in weights.items())
)
display(weighted.orderBy(F.desc("weighted_score")))

# COMMAND ----------

# 4. Architecture decision record (ADR) template.
adr = {
    "adr_id": "ADR-GM-001",
    "title": "Select ingestion pattern for GlobalMart orders",
    "status": "PROPOSED",
    "context": "Orders arrive from operational systems and must feed inventory and sales products.",
    "decision": "Use CDC/event streaming for low-latency changes; retain raw events in Bronze.",
    "alternatives": [
        "Scheduled full extracts",
        "Triggered incremental ingestion",
        "Source CDC to event broker and Structured Streaming",
        "Federated query without data movement",
    ],
    "consequences": [
        "Requires event schema/version governance and checkpoint operations",
        "Supports replay and downstream independent consumers",
        "Requires explicit late-event, duplicate and ordering semantics",
    ],
    "assumptions": ["Source supports reliable CDC or event publication"],
    "revisit_when": "Source capability, volume or freshness target changes",
}
print(adr)

# COMMAND ----------

# 5. Architecture review checklist.
review = [
    ("Business alignment", "Every workload maps to a business capability and owner"),
    ("Data contracts", "Schema, semantics, quality and change ownership are defined"),
    ("Integration", "Batch, streaming, federation or API choice is justified"),
    ("Governance", "Classification, access, lineage, retention and audit are designed"),
    ("Security", "Identity, network, secrets, encryption and threat model are reviewed"),
    ("Reliability", "SLO, retry, idempotency, RPO/RTO and failure modes are documented"),
    ("Performance", "Volume, concurrency, latency and growth assumptions are tested"),
    ("FinOps", "Cost attribution, budgets and unit economics are measurable"),
    ("Operations", "Monitoring, alerting, runbooks and support ownership are assigned"),
    ("Delivery", "CI/CD, environment promotion and rollback are defined"),
]
display(spark.createDataFrame(review, "review_area string, acceptance_criterion string"))

# COMMAND ----------

# Architecture principle:
# A scorecard informs a decision; it does not replace domain expertise,
# threat modelling, performance testing, or business-owner approval.
