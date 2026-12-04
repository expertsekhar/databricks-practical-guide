# Databricks notebook source
# MAGIC %md
# MAGIC # 30.2 — Enterprise Lakehouse Reference Blueprint
# MAGIC
# MAGIC Translate the logical architecture into data-product boundaries, workload patterns and operational interfaces. The example keeps platform governance central while assigning data-product semantics to business domains.

# COMMAND ----------

from pyspark.sql import functions as F

# 1. Domain-oriented data products.
products = [
    ("sales_orders", "Commerce", "Silver + Gold", "Sales analytics, forecasting", "Commerce data owner"),
    ("customer_360", "Customer", "Silver + Gold", "Personalisation, service, segmentation", "Customer data owner"),
    ("inventory_position", "Supply Chain", "Silver + Gold", "Replenishment, store operations", "Supply chain owner"),
    ("supplier_performance", "Procurement", "Silver + Gold", "Supplier scorecards, risk", "Procurement owner"),
    ("finance_actuals", "Finance", "Silver + Gold", "Close, profitability, planning", "Finance data owner"),
]
product_df = spark.createDataFrame(
    products,
    "product_name string, domain string, layers string, consumers string, owner string"
)
display(product_df)

# COMMAND ----------

# 2. Example data product contract.
# Contract metadata is illustrative. A production contract should be versioned,
# tested in CI and published to a discoverable registry/catalog.
sales_contract = {
    "product": "sales_orders",
    "contract_version": "1.0.0",
    "owner": "Commerce Data Product Team",
    "grain": "One row per accepted order line",
    "primary_key": ["order_id", "order_line_id"],
    "event_time": "order_created_at",
    "freshness_target_minutes": 30,
    "classification": "Confidential",
    "retention_policy": "Defined by enterprise records schedule",
    "quality_rules": [
        "order_id is not null",
        "order_line_id is not null",
        "net_amount >= 0",
        "order_created_at is a valid timestamp",
    ],
    "change_policy": "Backward-compatible additive changes preferred; breaking changes require a new major contract version",
}
print(sales_contract)

# COMMAND ----------

# 3. Select integration pattern based on source and consumer characteristics.
integration_patterns = [
    ("ERP transaction tables", "CDC to event/log or incremental landing", "Preserve source keys, commit position and replay"),
    ("SaaS CRM", "Managed connector or API extraction", "Respect API quotas, deletes and connector sync state"),
    ("Object storage files", "Auto Loader", "Schema evolution, rescued data and idempotent processing"),
    ("High-volume events", "Kafka/Kinesis + Structured Streaming", "Event time, watermark, checkpoint and duplicate semantics"),
    ("External SQL source", "Lakehouse Federation or ingestion", "Evaluate pushdown, source load, freshness and governance"),
    ("Partner data product", "Delta Sharing or controlled file/API exchange", "Recipient identity, contract, audit and revocation"),
]
display(spark.createDataFrame(
    integration_patterns,
    "source_type string, preferred_pattern string, design_controls string"
))

# COMMAND ----------

# 4. Analytical, ML, GenAI and operational serving patterns.
serving = [
    ("BI and dashboards", "Databricks SQL warehouse / governed BI connector", "Gold model, concurrency and query SLO"),
    ("Batch ML scoring", "Lakeflow Jobs + registered model + Delta output", "Versioned model, lineage and batch reconciliation"),
    ("Online inference", "Model Serving or approved online serving platform", "Latency, availability, auth and traffic controls"),
    ("RAG application", "Document ingestion + AI Search + grounded generation", "ACL-aware retrieval, freshness and evaluation"),
    ("AI agent", "Governed tools + orchestration + human approval", "Least privilege, bounded actions and traceability"),
    ("Operational application", "Application service + OLTP store/API", "Do not treat analytical Delta tables as a transactional OLTP API"),
]
display(spark.createDataFrame(
    serving,
    "consumer_pattern string, serving_option string, critical_design_control string"
))

# COMMAND ----------

# 5. Unity Catalog namespace convention.
# Adapt naming and isolation to enterprise account/workspace strategy.
namespace = [
    ("prod", "commerce", "bronze", "Raw order and commerce source records"),
    ("prod", "commerce", "silver", "Validated and conformed commerce data"),
    ("prod", "commerce", "gold", "Sales and commerce data products"),
    ("prod", "customer", "silver", "Conformed customer domain"),
    ("prod", "finance", "gold", "Finance business data products"),
]
display(spark.createDataFrame(
    namespace,
    "catalog_name string, domain_schema string, layer string, purpose string"
))

# COMMAND ----------

# 6. Example consumer-to-product access matrix.
# Implement access using Unity Catalog grants, groups, service principals,
# row filters and column masks as appropriate; do not use this matrix as ACL code.
access = [
    ("Sales analysts", "sales_orders", "Read Gold"),
    ("Data science", "sales_orders", "Read approved Silver/Gold features"),
    ("Customer service app", "customer_360", "Read narrowly scoped customer attributes"),
    ("Finance analysts", "finance_actuals", "Read Finance Gold"),
    ("External supplier", "supplier_performance", "Access only explicitly shared product"),
]
display(spark.createDataFrame(access, "consumer string, data_product string, intended_access string"))

# COMMAND ----------

# 7. Architecture boundary checks.
boundary_checks = [
    ("Analytical versus transactional", "Use an OLTP system for transactional application writes and state"),
    ("Raw versus curated", "Keep immutable/replayable raw evidence separate from validated business products"),
    ("Platform versus domain", "Platform team provides paved roads; domain teams own semantics and quality"),
    ("Control plane versus data plane", "Secure identities, workspace access, storage paths and network boundaries"),
    ("Online versus offline ML", "Define feature consistency and freshness between training and serving"),
    ("Human versus autonomous AI", "Require explicit approval for consequential or irreversible actions"),
]
display(spark.createDataFrame(boundary_checks, "boundary string, design_rule string"))

# COMMAND ----------

# Review prompts:
# - Can a consumer discover the product, owner, contract, quality and lineage?
# - Can each domain release independently without breaking shared consumers?
# - Are source replay, late-arriving events and schema changes handled?
# - Are sensitive columns protected consistently across SQL, ML and AI retrieval?
# - Does each serving path have a named owner and an operational SLO?
