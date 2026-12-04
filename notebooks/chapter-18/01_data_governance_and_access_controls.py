# Databricks notebook source
# MAGIC %md
# MAGIC # Chapter 18.1 — Data Governance and Access Controls
# MAGIC
# MAGIC Build a governance baseline for GlobalMart data products using classification, ownership, least privilege and policy-aware access patterns.

# COMMAND ----------
from pyspark.sql import functions as F
from pyspark.sql import types as T

# COMMAND ----------
# MAGIC %md
# MAGIC ## 1. Define a data classification model
# MAGIC
# MAGIC Classifications must be approved by the organization's policy. This example is illustrative, not a universal legal taxonomy.

# COMMAND ----------
classification_rules = [
    ("product_catalog", "INTERNAL", "Product data steward", "Approved employee analytics"),
    ("orders", "CONFIDENTIAL", "Commerce data owner", "Purpose-limited operational access"),
    ("customer_contact", "RESTRICTED", "Customer data owner", "Explicit business need and approved identity"),
    ("aggregated_sales", "INTERNAL", "Finance data owner", "Approved management reporting"),
]
classification_df = spark.createDataFrame(
    classification_rules,
    ["data_product","classification","owner","access_guidance"]
)
display(classification_df)

# COMMAND ----------
# MAGIC %md
# MAGIC ## 2. Create a governance inventory

# COMMAND ----------
inventory_schema = T.StructType([
    T.StructField("catalog_name", T.StringType(), False),
    T.StructField("schema_name", T.StringType(), False),
    T.StructField("object_name", T.StringType(), False),
    T.StructField("business_owner", T.StringType(), False),
    T.StructField("data_steward", T.StringType(), False),
    T.StructField("classification", T.StringType(), False),
    T.StructField("purpose", T.StringType(), False),
    T.StructField("retention_days", T.IntegerType(), True),
])
inventory = spark.createDataFrame([
    ("main","globalmart","orders","Commerce Director","Commerce Steward","CONFIDENTIAL","Order operations and approved analytics",730),
    ("main","globalmart","customer_contact","Customer Director","Customer Steward","RESTRICTED","Customer support and approved communications",365),
    ("main","globalmart","daily_sales","Finance Director","Finance Steward","INTERNAL","Management reporting",1825),
], inventory_schema)
display(inventory)

# COMMAND ----------
# MAGIC %md
# MAGIC ## 3. Apply least-privilege Unity Catalog grants
# MAGIC
# MAGIC Use groups and service principals rather than individual grants. Review inherited privileges and workspace bindings. The statements below are templates; adapt names and validate the current privilege model.

# COMMAND ----------
# MAGIC %sql
# MAGIC -- Example only. Run after confirming catalog/schema ownership and approvals.
# MAGIC -- GRANT USE CATALOG ON CATALOG main TO globalmart_analysts;
# MAGIC -- GRANT USE SCHEMA ON SCHEMA main.globalmart TO globalmart_analysts;
# MAGIC -- GRANT SELECT ON TABLE main.globalmart.daily_sales TO globalmart_analysts;
# MAGIC -- Do not grant access to restricted customer columns unless approved.
# MAGIC -- Prefer narrowly scoped service principals for scheduled jobs and agents.

# COMMAND ----------
# MAGIC %md
# MAGIC ## 4. Demonstrate masking as a presentation control
# MAGIC
# MAGIC Masking is not a substitute for source authorization. Users must still be authorized to access the table.

# COMMAND ----------
sample_customers = spark.createDataFrame([
    ("C001","alex@example.invalid","INTERNAL"),
    ("C002","priya@example.invalid","RESTRICTED"),
], ["customer_id","email","classification"])

def mask_email(email):
    if email is None or "@" not in email:
        return None
    local, domain = email.split("@", 1)
    return (local[:1] + "***@" + domain) if local else "***@" + domain

mask_email_udf = F.udf(mask_email, T.StringType())
display(sample_customers.withColumn("email_masked", mask_email_udf("email")))

# COMMAND ----------
# MAGIC %md
# MAGIC ## 5. Row-level access design
# MAGIC
# MAGIC A production row filter should use a governed entitlement mapping, trusted identity context and deny-by-default behaviour. Never treat a user-supplied parameter as proof of identity.

# COMMAND ----------
entitlements = spark.createDataFrame([
    ("analyst_east","EAST"),
    ("analyst_west","WEST"),
], ["principal_group","permitted_region"])
display(entitlements)

# COMMAND ----------
# MAGIC %sql
# MAGIC -- Conceptual row-filter function template; verify identity functions and SQL
# MAGIC -- syntax supported in your Databricks Runtime/account.
# MAGIC -- CREATE FUNCTION main.globalmart.region_access(region STRING)
# MAGIC -- RETURN EXISTS (
# MAGIC --   SELECT 1 FROM main.security.region_entitlements e
# MAGIC --   WHERE e.principal_group = current_group()
# MAGIC --     AND e.permitted_region = region
# MAGIC -- );
# MAGIC -- Test with both authorized and unauthorized identities before applying.

# COMMAND ----------
# MAGIC %md
# MAGIC ## 6. Governance validation checks

# COMMAND ----------
required_fields = ["business_owner","data_steward","classification","purpose"]
missing_inventory = inventory.select(
    "object_name",
    *[F.when(F.col(c).isNull() | (F.trim(F.col(c)) == ""), F.lit(c)).alias(c) for c in required_fields]
)
display(missing_inventory)

# COMMAND ----------
# MAGIC %md
# MAGIC ## Key takeaways
# MAGIC - Unity Catalog is a governance enforcement layer, not a substitute for ownership and policy.
# MAGIC - Use groups, service principals and least privilege.
# MAGIC - Classification and access purpose should travel with data products.
# MAGIC - Test masking and row filters as security controls, including denial cases.
# MAGIC - Record ownership, retention, lineage and review evidence.
