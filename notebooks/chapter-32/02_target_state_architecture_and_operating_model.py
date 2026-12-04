# Databricks notebook source
# MAGIC %md
# MAGIC # 32.2 — Target-State Architecture and Operating Model
# MAGIC
# MAGIC Define the platform capabilities, domain responsibilities and service interfaces needed to operate an enterprise lakehouse and AI ecosystem.

# COMMAND ----------

from pyspark.sql import functions as F

# 1. Reference capability map.
capabilities = [
    ("Source integration", "ERP, CRM, SaaS, databases, files, APIs, IoT", "Source system owners"),
    ("Ingestion and transport", "Batch, CDC, event streaming, file discovery", "Data platform team"),
    ("Lakehouse data foundation", "Delta tables, medallion layers, storage lifecycle", "Platform and domain teams"),
    ("Governance and discovery", "Catalog, permissions, lineage, classification, audit", "Data governance"),
    ("Data product engineering", "Contracts, quality, semantic models, documentation", "Domain data product owners"),
    ("Analytics and BI", "SQL warehouses, dashboards, metrics and exploration", "Analytics product teams"),
    ("ML and GenAI", "Experiments, model lifecycle, RAG, evaluation and serving", "AI product teams"),
    ("Application integration", "APIs, event interfaces, workflow and business applications", "Application owners"),
    ("Operations and FinOps", "SLOs, incident response, cost attribution and capacity", "Platform operations"),
]
display(spark.createDataFrame(
    capabilities, "capability string, platform_responsibility string, accountable_group string"
))

# COMMAND ----------

# 2. Example domain data-product catalogue.
products = [
    ("customer_profile", "Customer", "Customer 360", "Daily", "Curated", "Customer domain owner"),
    ("sales_order", "Commercial", "Order lifecycle", "Near real time", "Curated", "Commercial domain owner"),
    ("inventory_position", "Supply Chain", "Inventory availability", "Hourly", "Curated", "Supply chain owner"),
    ("asset_condition", "Manufacturing", "Equipment condition", "Streaming/micro-batch", "Curated", "Plant asset owner"),
    ("finance_actuals", "Finance", "Financial performance", "Daily", "Restricted", "Finance data owner"),
]
catalogue = spark.createDataFrame(
    products,
    "product_name string, domain string, business_purpose string, freshness_target string, classification string, accountable_owner string"
)
display(catalogue)

# COMMAND ----------

# 3. Responsibility matrix (simplified RACI-style ownership).
responsibilities = [
    ("Platform reliability", "Platform engineering", "Domain teams", "Security and operations"),
    ("Data meaning and quality", "Domain data owner", "Data engineering", "Governance council"),
    ("Access policy", "Data owner and governance", "Platform engineering", "Security"),
    ("Model performance", "AI product owner", "ML engineering", "Risk and business owner"),
    ("Business adoption", "Process owner", "Change lead", "Executive sponsor"),
    ("Cost accountability", "Platform FinOps", "Workload owner", "Finance"),
]
display(spark.createDataFrame(
    responsibilities, "responsibility string, accountable string, responsible string, consulted string"
))

# COMMAND ----------

# 4. Service-level objective examples. Set targets from business criticality and measured capability.
slos = [
    ("Tier 1 operational data product", "Freshness", "99% of scheduled updates within agreed freshness window"),
    ("Tier 1 operational data product", "Availability", "Business-calendar availability target approved by owner"),
    ("Streaming event product", "Processing latency", "p95 end-to-end latency target defined by workflow"),
    ("ML inference service", "Latency and quality", "p95 latency and quality thresholds jointly approved"),
    ("GenAI assistant", "Groundedness and safety", "Evaluation thresholds plus escalation and refusal behaviour"),
]
display(spark.createDataFrame(slos, "service_tier string, objective string, example_target string"))

# COMMAND ----------

# 5. Operating cadence.
cadence = [
    ("Daily", "Pipeline health, incidents, failed data quality checks and spend anomalies"),
    ("Weekly", "Product delivery, SLO trends, adoption blockers and cost exceptions"),
    ("Monthly", "Domain data-product review, model monitoring and value tracking"),
    ("Quarterly", "Architecture, risk, portfolio, capacity and investment review"),
]
display(spark.createDataFrame(cadence, "frequency string, review_agenda string"))

# COMMAND ----------

# A federated model works only with explicit ownership, shared standards and escalation paths.
# A central platform team should enable domains, not become the default owner of every data meaning.
