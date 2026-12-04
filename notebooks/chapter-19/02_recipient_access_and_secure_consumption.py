# Databricks notebook source
# MAGIC %md
# MAGIC # Chapter 19.2 — Recipient Access and Secure Consumption
# MAGIC
# MAGIC Understand how recipients activate and consume shared data, and how providers constrain exposure.

# COMMAND ----------
from pyspark.sql import functions as F

# COMMAND ----------
# MAGIC %md
# MAGIC ## 1. Sharing modes
# MAGIC
# MAGIC Databricks-to-Databricks sharing: provider and recipient use supported Databricks account/metastore identities.
# MAGIC
# MAGIC Open Delta Sharing: recipient consumes through a supported Delta Sharing client or connector using an activation credential/profile. Protect that credential like a secret.
# MAGIC
# MAGIC Exact setup, supported clients and features vary by account, cloud and product version.

# COMMAND ----------
# MAGIC %md
# MAGIC ## 2. Provider-side data minimisation

# COMMAND ----------
source = spark.createDataFrame([
    ("O-2001","C-001","P-101","2026-11-10","NORTH",2,1000.0),
    ("O-2002","C-002","P-102","2026-11-10","SOUTH",1,500.0),
    ("O-2003","C-003","P-101","2026-11-11","NORTH",1,500.0),
], ["order_id","customer_id","product_id","order_date","region","quantity","net_amount"])

partner_view = (
    source.groupBy("product_id","order_date","region")
    .agg(F.sum("quantity").alias("units_sold"),F.sum("net_amount").alias("net_sales"))
)
display(partner_view)

# COMMAND ----------
# MAGIC %md
# MAGIC ## 3. Consumer-side access examples
# MAGIC
# MAGIC For Databricks-to-Databricks sharing, the recipient discovers the provider's share in its metastore and creates a catalog from the share. These commands are templates; adapt names and privileges.

# COMMAND ----------
# MAGIC %sql
# MAGIC -- Recipient workspace template:
# MAGIC -- SHOW SHARES IN PROVIDER provider_name;
# MAGIC -- DESCRIBE SHARE provider_name.share_name;
# MAGIC -- CREATE CATALOG partner_catalog
# MAGIC -- USING SHARE provider_name.share_name;
# MAGIC -- GRANT USE CATALOG ON CATALOG partner_catalog TO partner_analysts;
# MAGIC -- GRANT USE SCHEMA ON SCHEMA partner_catalog.default TO partner_analysts;

# COMMAND ----------
# MAGIC %md
# MAGIC ## 4. Open sharing consumption
# MAGIC
# MAGIC A recipient may use a compatible Delta Sharing client and a protected profile file. Do not paste credentials into notebooks, source control, logs or tickets. Store secrets in an approved secret manager and rotate/revoke them according to policy.
# MAGIC
# MAGIC Example client pattern (install and version-pin the client in an approved environment):
# MAGIC
# MAGIC ```python
# MAGIC # from delta_sharing import SharingClient
# MAGIC # client = SharingClient("/secure/path/recipient-profile.share")
# MAGIC # tables = client.list_all_tables()
# MAGIC # shared_df = delta_sharing.load_as_spark(
# MAGIC #     "file:///secure/path/recipient-profile.share#share_name.schema_name.table_name"
# MAGIC # )
# MAGIC # display(shared_df)
# MAGIC ```
# MAGIC
# MAGIC Validate the current Delta Sharing client API and deployment requirements before use.

# COMMAND ----------
# MAGIC %md
# MAGIC ## 5. Recipient-side governance
# MAGIC - Validate provider identity and approved share purpose.
# MAGIC - Keep activation profiles and credentials out of source control.
# MAGIC - Grant recipient-side access only to intended groups.
# MAGIC - Track downstream copies, derived data and retention obligations.
# MAGIC - Respect provider terms, contractual restrictions and applicable law.
# MAGIC - Monitor freshness, schema changes and query failures.

# COMMAND ----------
# MAGIC %md
# MAGIC ## 6. Contract and schema checks

# COMMAND ----------
required_columns = {"product_id","order_date","region","units_sold","net_sales"}
actual_columns = set(partner_view.columns)
missing_columns = sorted(required_columns - actual_columns)
assert not missing_columns, f"Share contract missing columns: {missing_columns}"
assert partner_view.filter(F.col("net_sales") < 0).count() == 0
print("Illustrative data product contract checks passed.")

# COMMAND ----------
# MAGIC %md
# MAGIC ## Key takeaways
# MAGIC Sharing does not remove the recipient's governance responsibilities. Secure activation, least privilege, schema contracts and downstream data controls remain essential.
