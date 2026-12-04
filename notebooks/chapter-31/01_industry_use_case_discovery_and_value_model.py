# Databricks notebook source
# MAGIC %md
# MAGIC # 31.1 — Industry Use-Case Discovery and Value Modelling
# MAGIC
# MAGIC A useful industry solution begins with a business decision or operational action. This notebook creates a cross-industry portfolio, maps common data domains and models illustrative value hypotheses.

# COMMAND ----------

from pyspark.sql import functions as F

# 1. Industry opportunity portfolio. Scores are workshop hypotheses, not benchmarks.
opportunities = [
    ("Retail", "Demand forecasting", "Reduce stockouts and excess inventory", "Batch ML", 5, 4, 4),
    ("Retail", "Customer service assistant", "Reduce service effort and improve answer consistency", "RAG", 4, 4, 3),
    ("Manufacturing", "Predictive maintenance", "Reduce unplanned equipment downtime", "Streaming + ML", 5, 4, 4),
    ("Manufacturing", "Visual quality inspection", "Detect defects earlier in production", "Computer vision", 4, 4, 3),
    ("Banking", "Transaction fraud signals", "Prioritise suspicious activity for investigation", "Streaming + ML", 5, 5, 4),
    ("Healthcare", "Capacity and demand planning", "Improve staffing and resource utilisation", "Forecasting", 4, 3, 3),
    ("Energy", "Renewable generation forecast", "Improve generation and dispatch planning", "Forecasting", 5, 4, 4),
    ("Logistics", "Shipment ETA prediction", "Improve delivery reliability and exception handling", "Streaming + ML", 4, 4, 4),
]
opp = spark.createDataFrame(
    opportunities,
    "industry string, use_case string, outcome string, pattern string, value_score int, feasibility_score int, data_readiness_score int"
)
display(opp.orderBy(F.desc("value_score"), F.desc("feasibility_score")))

# COMMAND ----------

# 2. Cross-industry data domain map.
domains = [
    ("Customer", "Retail, banking, healthcare", "Identity, consent, profile, interactions"),
    ("Product and asset", "Retail, manufacturing, energy", "Product hierarchy, equipment, asset state"),
    ("Transaction", "Retail, banking, healthcare", "Orders, payments, claims, work orders"),
    ("Event and telemetry", "Manufacturing, energy, logistics", "Sensor readings, status changes, location events"),
    ("Supplier and partner", "Retail, manufacturing, logistics", "Supplier, contract, shipment, service levels"),
    ("Workforce and operations", "All industries", "Skills, shifts, tasks, operational capacity"),
]
display(spark.createDataFrame(
    domains,
    "domain string, applicable_industries string, representative_entities string"
))

# COMMAND ----------

# 3. Illustrative value model: annual benefit less annual operating cost.
# Replace assumptions with finance-approved baselines and measured outcomes.
value_inputs = [
    ("Retail inventory optimisation", 1200000.0, 0.08, 180000.0),
    ("Manufacturing maintenance", 2000000.0, 0.06, 260000.0),
    ("Logistics ETA and exceptions", 900000.0, 0.10, 150000.0),
]
value_df = spark.createDataFrame(
    value_inputs,
    "initiative string, addressable_annual_cost double, assumed_improvement_fraction double, annual_solution_cost double"
)
value_df = (value_df
    .withColumn("gross_annual_benefit", F.col("addressable_annual_cost") * F.col("assumed_improvement_fraction"))
    .withColumn("net_annual_benefit", F.col("gross_annual_benefit") - F.col("annual_solution_cost"))
    .withColumn("simple_roi_fraction", F.when(F.col("annual_solution_cost") > 0,
        F.col("net_annual_benefit") / F.col("annual_solution_cost"))))
display(value_df)

# COMMAND ----------

# 4. Use-case intake template.
intake = {
    "industry": "REPLACE",
    "business_process": "REPLACE",
    "decision_or_action": "REPLACE",
    "process_owner": "REPLACE",
    "data_product_owner": "REPLACE",
    "baseline_metric": "REPLACE_WITH_MEASURED_BASELINE",
    "target_metric": "REPLACE_WITH_APPROVED_TARGET",
    "source_systems": [],
    "data_classification": "REPLACE",
    "freshness_requirement": "REPLACE",
    "human_approval_required": True,
    "adoption_measure": "REPLACE",
}
print(intake)

# COMMAND ----------

# 5. Prioritisation should include delivery risk and change readiness, not only model accuracy.
prioritisation = [
    ("Value and measurable impact", "Is there an agreed baseline and business owner?"),
    ("Data readiness", "Are source data, rights, quality and history sufficient?"),
    ("Workflow integration", "Will output reach the person or system taking action?"),
    ("Risk and governance", "Are privacy, safety, fairness and audit controls defined?"),
    ("Adoption", "Are process owners trained and incentives aligned?"),
    ("Economics", "Are build, run, change and human-review costs included?"),
]
display(spark.createDataFrame(prioritisation, "dimension string, review_question string"))

# COMMAND ----------

# Avoid treating a high opportunity score as an investment approval.
# Validate causality, adoption, operational constraints and realised value.
