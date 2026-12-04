# Databricks notebook source
# MAGIC %md
# MAGIC # 32.3 — Maturity Assessment and Transformation Roadmap
# MAGIC
# MAGIC Assess current capabilities, identify constraints and build a phased roadmap. The sample scores and time horizons are illustrative and must be calibrated to enterprise context.

# COMMAND ----------

from pyspark.sql import functions as F

# 1. Maturity scale: 1 = ad hoc, 5 = optimised and continuously improving.
maturity = [
    ("Strategy and value management", 2, "No consistent benefits baseline"),
    ("Data architecture", 2, "Point-to-point integration and inconsistent models"),
    ("Data quality and ownership", 2, "Limited domain accountability"),
    ("Governance and privacy", 3, "Core controls exist but coverage varies"),
    ("Platform engineering", 2, "Manual release and environment setup"),
    ("Analytics adoption", 3, "Dashboards exist but metric definitions differ"),
    ("ML and GenAI lifecycle", 1, "Isolated proofs of concept"),
    ("Reliability and FinOps", 2, "Limited SLO and workload-level cost visibility"),
    ("People and change", 2, "Skills and adoption vary by function"),
]
m = spark.createDataFrame(maturity, "capability string, current_score int, evidence_or_gap string")
display(m.orderBy("current_score"))

# COMMAND ----------

# 2. Gap analysis against an illustrative target state.
target = m.withColumn("target_score", F.lit(4)).withColumn(
    "maturity_gap", F.col("target_score") - F.col("current_score")
)
display(target.orderBy(F.desc("maturity_gap")))

# COMMAND ----------

# 3. Three-horizon roadmap. Sequence is indicative; adjust to dependencies and capacity.
roadmap = [
    ("Horizon 1 — Establish", "0–6 months", "Governance foundations, priority data products, platform baseline, first measurable use cases", "Approved architecture, data ownership, secure platform, first production releases"),
    ("Horizon 2 — Scale", "6–18 months", "Reusable ingestion, domain data products, enterprise analytics, ML lifecycle, CI/CD and FinOps", "Multiple domains onboarded, monitored products, repeatable delivery and adoption"),
    ("Horizon 3 — Optimise", "18–36 months", "Real-time intelligence, governed GenAI/agents, ecosystem sharing and continuous optimisation", "Portfolio-level value evidence, resilient operations and scaled responsible AI"),
]
display(spark.createDataFrame(
    roadmap, "horizon string, indicative_duration string, focus string, exit_criteria string"
))

# COMMAND ----------

# 4. Dependency-aware workstream register.
workstreams = [
    ("Governance and identity", "Foundation", "Security, legal, data owners", "Access and classification model approved"),
    ("Platform landing zone", "Foundation", "Cloud, network, security", "Environments, identity and monitoring ready"),
    ("Data product pilot", "Business outcome", "Source owners, domain SMEs", "Contract, quality and consumer acceptance"),
    ("Analytics and workflow", "Business outcome", "Business process owner", "Adopted workflow and measured baseline"),
    ("ML/GenAI pilot", "Advanced capability", "Data readiness, risk review", "Evaluation, human oversight and fallback"),
    ("Scale and operations", "Scale", "Platform operations, FinOps", "SLOs, support model and cost attribution"),
]
display(spark.createDataFrame(
    workstreams, "workstream string, type string, key_dependencies string, release_gate string"
))

# COMMAND ----------

# 5. Executive scorecard definitions.
scorecard = [
    ("Business value", "Verified benefit realised versus approved baseline"),
    ("Adoption", "Active users and percentage of eligible workflow using the product"),
    ("Data trust", "Critical data quality pass rate and contract compliance"),
    ("Reliability", "SLO attainment, incident frequency and recovery time"),
    ("Delivery performance", "Lead time, deployment frequency and change failure rate"),
    ("AI quality and risk", "Evaluation outcomes, drift, escalation and policy incidents"),
    ("Unit economics", "Cost per query, prediction, workflow or successful business outcome"),
    ("People capability", "Role-based skills progression and product ownership coverage"),
]
display(spark.createDataFrame(scorecard, "dimension string, measure_definition string"))

# COMMAND ----------

# 6. Illustrative readiness gate.
readiness = [
    ("Business", "Named sponsor, process owner and measurable baseline"),
    ("Data", "Rights, quality, lineage, contracts and accountable owner"),
    ("Architecture", "NFRs, threat model, integration and recovery design"),
    ("AI", "Evaluation, explainability where appropriate, human oversight and rollback"),
    ("Operations", "Monitoring, SLOs, runbooks, support and cost ownership"),
    ("Adoption", "Training, workflow change, communications and feedback loop"),
]
display(spark.createDataFrame(readiness, "dimension string, minimum_release_evidence string"))

# COMMAND ----------

# Do not equate roadmap completion with value realisation.
# Track usage, process outcomes and total cost after each release.
