# Databricks notebook source
# MAGIC %md
# MAGIC # 32.1 — Enterprise Strategy and Transformation Portfolio
# MAGIC
# MAGIC Translate strategic goals into a prioritised portfolio of data and AI initiatives. Scores below are illustrative workshop inputs, not investment recommendations.

# COMMAND ----------

from pyspark.sql import functions as F

# 1. Enterprise strategic themes and measurable outcomes.
themes = [
    ("Customer intelligence", "Improve customer experience and retention", "Retention, customer effort, conversion"),
    ("Operational excellence", "Improve throughput, quality and asset utilisation", "OEE, cycle time, defect rate, downtime"),
    ("Supply chain resilience", "Improve availability and predictability", "OTIF, inventory turns, forecast error"),
    ("Financial performance", "Improve cash conversion and decision speed", "DSO, forecast accuracy, close-cycle time"),
    ("Responsible AI", "Scale trustworthy AI-enabled workflows", "Adoption, groundedness, incident rate, review rate"),
]
display(spark.createDataFrame(themes, "theme string, strategic_outcome string, example_measures string"))

# COMMAND ----------

# 2. Illustrative transformation portfolio.
portfolio = [
    ("Customer 360 data product", "Customer intelligence", 5, 4, 4, 3, "Foundation"),
    ("Demand and inventory intelligence", "Supply chain resilience", 5, 4, 4, 4, "Business outcome"),
    ("Manufacturing asset health", "Operational excellence", 5, 3, 3, 4, "Business outcome"),
    ("Finance performance cockpit", "Financial performance", 4, 4, 4, 3, "Business outcome"),
    ("Enterprise knowledge assistant", "Responsible AI", 3, 3, 3, 4, "AI capability"),
    ("Unified governance and lineage", "Responsible AI", 5, 5, 4, 3, "Foundation"),
]
p = spark.createDataFrame(
    portfolio,
    "initiative string, strategic_theme string, value_score int, feasibility_score int, readiness_score int, risk_score int, portfolio_type string"
)
# A simple prioritisation aid: risk is a penalty; governance review remains mandatory.
p = p.withColumn(
    "illustrative_priority_score",
    F.col("value_score") * 0.35 + F.col("feasibility_score") * 0.25
    + F.col("readiness_score") * 0.25 - F.col("risk_score") * 0.15
)
display(p.orderBy(F.desc("illustrative_priority_score")))

# COMMAND ----------

# 3. Benefits map: connect platform outputs to operational outcomes.
benefits = [
    ("Trusted data products", "Consistent metrics and reusable data", "Reduced reconciliation effort"),
    ("Reliable pipelines", "Fresh and dependable information", "Faster operational decisions"),
    ("Governed analytics", "Shared decision dashboards", "Improved management visibility"),
    ("Validated ML", "Predictions and prioritised signals", "Better planning and exception handling"),
    ("Grounded GenAI", "Contextual knowledge assistance", "Reduced search and drafting effort"),
    ("Operational integration", "Recommendations reach workflow owners", "Adoption and measurable process change"),
]
display(spark.createDataFrame(
    benefits, "capability string, immediate_output string, potential_business_outcome string"
))

# COMMAND ----------

# 4. Investment case template. Populate with finance-approved inputs.
investment_case = {
    "initiative": "REPLACE",
    "one_time_build_cost": None,
    "annual_platform_cost": None,
    "annual_people_and_support_cost": None,
    "annual_change_and_training_cost": None,
    "baseline_process_cost": None,
    "target_process_cost": None,
    "adoption_assumption": None,
    "measurement_owner": "REPLACE",
    "benefit_realisation_date": "REPLACE",
}
print(investment_case)

# COMMAND ----------

# 5. Portfolio governance gates.
gates = [
    ("Discovery", "Named business owner, problem statement and baseline"),
    ("Architecture", "Approved design, data contracts, NFRs and threat review"),
    ("Build", "Automated tests, quality checks and traceable changes"),
    ("Pilot", "User acceptance, measured adoption and fallback procedure"),
    ("Production", "Operational owner, SLOs, monitoring, support and cost controls"),
    ("Scale", "Evidence of realised value and reusable product capability"),
]
display(spark.createDataFrame(gates, "gate string, minimum_evidence string"))

# COMMAND ----------

# Portfolio scores support discussion; they do not replace accountable decisions.
