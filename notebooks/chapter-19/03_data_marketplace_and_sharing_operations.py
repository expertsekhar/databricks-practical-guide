# Databricks notebook source
# MAGIC %md
# MAGIC # Chapter 19.3 — Data Marketplace and Sharing Operations
# MAGIC
# MAGIC Organise data products for discovery, approval, publication, monitoring and retirement.

# COMMAND ----------
from pyspark.sql import functions as F
from pyspark.sql import types as T

# COMMAND ----------
# MAGIC %md
# MAGIC ## 1. Build a data product catalogue

# COMMAND ----------
products = [
    ("DP-001","Daily Product Sales","Commerce","INTERNAL","Daily","Commerce Data Owner","APPROVED"),
    ("DP-002","Regional Inventory Snapshot","Supply Chain","CONFIDENTIAL","Hourly","Supply Chain Data Owner","REVIEW"),
    ("DP-003","Customer Contact Export","Customer Operations","RESTRICTED","On demand","Customer Data Owner","REJECTED"),
]
schema = T.StructType([
    T.StructField("product_id",T.StringType(),False),
    T.StructField("product_name",T.StringType(),False),
    T.StructField("domain",T.StringType(),False),
    T.StructField("classification",T.StringType(),False),
    T.StructField("freshness_target",T.StringType(),False),
    T.StructField("owner",T.StringType(),False),
    T.StructField("publication_status",T.StringType(),False),
])
catalog = spark.createDataFrame(products,schema)
display(catalog)

# COMMAND ----------
# MAGIC %md
# MAGIC ## 2. Define a publication workflow
# MAGIC
# MAGIC A marketplace listing should include a business description, owner, schema, sample, classification, refresh expectation, quality indicators, permitted purpose, terms and support contact.

# COMMAND ----------
workflow = [
    (1,"Propose","Business owner submits product purpose and target consumers."),
    (2,"Classify","Data steward confirms classification and permitted use."),
    (3,"Assess","Privacy, security, legal and architecture reviews are completed as applicable."),
    (4,"Prepare","Engineering publishes a curated table or view with quality and freshness checks."),
    (5,"Approve","Data product owner authorizes named recipients and terms."),
    (6,"Publish","Catalogue entry and share are made available."),
    (7,"Operate","Monitor access, quality, freshness, schema and incidents."),
    (8,"Retire","Revoke access and communicate end-of-life and retention requirements."),
]
display(spark.createDataFrame(workflow,["step","stage","activity"]))

# COMMAND ----------
# MAGIC %md
# MAGIC ## 3. Sharing operations register

# COMMAND ----------
sharing_ops = [
    ("approved_retail_partner","globalmart_partner_share","Daily Product Sales","ACTIVE","2026-11-01"),
    ("supply_chain_partner","inventory_partner_share","Regional Inventory Snapshot","PENDING_REVIEW",""),
]
ops_schema = T.StructType([
    T.StructField("recipient",T.StringType(),False),
    T.StructField("share_name",T.StringType(),False),
    T.StructField("data_product",T.StringType(),False),
    T.StructField("status",T.StringType(),False),
    T.StructField("last_access_review",T.StringType(),True),
])
ops = spark.createDataFrame(sharing_ops,ops_schema)
display(ops)

# COMMAND ----------
# MAGIC %md
# MAGIC ## 4. Operational monitoring dimensions
# MAGIC - Active shares and recipients.
# MAGIC - Recipient access reviews and unused recipients.
# MAGIC - Data freshness and quality contract failures.
# MAGIC - Schema changes and compatibility incidents.
# MAGIC - Failed access attempts and credential lifecycle events.
# MAGIC - Data product ownership and overdue review status.
# MAGIC - Revocation completion and downstream notification.

# COMMAND ----------
# MAGIC %md
# MAGIC ## 5. Lifecycle and incident response
# MAGIC When a recipient relationship ends or a credential is suspected compromised:
# MAGIC 1. Confirm incident scope and accountable owner.
# MAGIC 2. Disable or revoke recipient access using the supported sharing administration workflow.
# MAGIC 3. Rotate/revoke affected credentials where applicable.
# MAGIC 4. Preserve audit evidence and identify downstream data copies.
# MAGIC 5. Notify stakeholders under contractual and legal requirements.
# MAGIC 6. Review derived data, retention and deletion obligations.
# MAGIC 7. Re-approve before restoring access.

# COMMAND ----------
# MAGIC %md
# MAGIC ## 6. Marketplace readiness scorecard

# COMMAND ----------
readiness = [
    ("Business owner and purpose",True),
    ("Classification and privacy review",True),
    ("Schema and data contract",True),
    ("Quality and freshness checks",True),
    ("Recipient approval and terms",False),
    ("Monitoring and audit",True),
    ("Revocation and retirement plan",False),
]
ready_df = spark.createDataFrame(readiness,["control","complete"])
display(ready_df)
print("Readiness percentage:", round(100 * ready_df.filter("complete").count() / ready_df.count(), 1))

# COMMAND ----------
# MAGIC %md
# MAGIC ## Key takeaways
# MAGIC A data marketplace is a governed product operating model, not merely a catalogue UI. Discovery, entitlement, quality, contracts, support and retirement must work together.
