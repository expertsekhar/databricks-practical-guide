# Databricks notebook source
# MAGIC %md
# MAGIC # Chapter 19.1 — Delta Sharing Architecture and Provider Setup
# MAGIC
# MAGIC Design and prepare a governed data share for GlobalMart's external partners.

# COMMAND ----------
from pyspark.sql import functions as F

# COMMAND ----------
# MAGIC %md
# MAGIC ## 1. Delta Sharing concepts
# MAGIC - Provider: organization publishing data.
# MAGIC - Share: named collection of tables and supported shareable assets.
# MAGIC - Recipient: external organization or approved consumer identity.
# MAGIC - Activation: mechanism by which a recipient obtains access, depending on sharing mode.
# MAGIC - Recipient consumption: querying shared data through a supported client or Databricks workspace.
# MAGIC
# MAGIC Delta Sharing is an open protocol for secure data sharing. It is not the same as granting direct access to the provider's storage account.

# COMMAND ----------
# MAGIC %md
# MAGIC ## 2. Prepare a shareable GlobalMart product dataset

# COMMAND ----------
orders = spark.createDataFrame([
    ("O-1001","P-101","2026-11-01","NORTH",2,1200.0),
    ("O-1002","P-102","2026-11-01","SOUTH",1,850.0),
    ("O-1003","P-101","2026-11-02","NORTH",3,1800.0),
    ("O-1004","P-103","2026-11-02","WEST",1,450.0),
], ["order_id","product_id","order_date","region","quantity","net_amount"])

partner_sales = (
    orders.groupBy("product_id","order_date","region")
    .agg(F.sum("quantity").alias("units_sold"),F.sum("net_amount").alias("net_sales"))
)
display(partner_sales)

# COMMAND ----------
# MAGIC %md
# MAGIC ## 3. Publish a curated Delta table
# MAGIC
# MAGIC Use a governed catalog and schema. Select an approved catalog, table owner and storage model. Avoid publishing raw customer identifiers or unnecessary columns.

# COMMAND ----------
# MAGIC %sql
# MAGIC -- Example deployment template. Confirm catalog/schema and ownership first.
# MAGIC -- CREATE SCHEMA IF NOT EXISTS main.partner_data;
# MAGIC -- CREATE TABLE IF NOT EXISTS main.partner_data.daily_product_sales
# MAGIC -- USING DELTA
# MAGIC -- AS SELECT product_id, order_date, region,
# MAGIC --          SUM(quantity) AS units_sold,
# MAGIC --          SUM(net_amount) AS net_sales
# MAGIC --    FROM main.globalmart.orders
# MAGIC --   GROUP BY product_id, order_date, region;

# COMMAND ----------
# MAGIC %md
# MAGIC ## 4. Provider-side share lifecycle
# MAGIC
# MAGIC Conceptual SQL template. Replace names, verify current syntax and obtain required privileges before execution.

# COMMAND ----------
# MAGIC %sql
# MAGIC -- CREATE SHARE globalmart_partner_share;
# MAGIC -- ALTER SHARE globalmart_partner_share
# MAGIC -- ADD TABLE main.partner_data.daily_product_sales;
# MAGIC -- DESCRIBE SHARE globalmart_partner_share;
# MAGIC -- SHOW ALL IN SHARE globalmart_partner_share;

# COMMAND ----------
# MAGIC %md
# MAGIC ## 5. Recipient creation and assignment
# MAGIC
# MAGIC Recipient creation differs by sharing mode. Open Delta Sharing commonly uses a recipient activation credential/profile. Databricks-to-Databricks sharing uses recipient metastore identity and account-level configuration.

# COMMAND ----------
# MAGIC %sql
# MAGIC -- Open sharing example only; verify recipient creation and activation flow.
# MAGIC -- CREATE RECIPIENT approved_retail_partner;
# MAGIC -- ALTER SHARE globalmart_partner_share
# MAGIC -- ADD RECIPIENT approved_retail_partner;
# MAGIC -- SHOW RECIPIENTS;
# MAGIC -- DESCRIBE RECIPIENT approved_retail_partner;

# COMMAND ----------
# MAGIC %md
# MAGIC ## 6. Data product publication checklist
# MAGIC - Named business owner and technical steward.
# MAGIC - Documented purpose, recipient and permitted use.
# MAGIC - Data minimisation and classification review.
# MAGIC - Quality, freshness and schema contract.
# MAGIC - Retention, revocation and incident process.
# MAGIC - Access and usage review evidence.
# MAGIC
# MAGIC ## Key takeaways
# MAGIC Publish curated, purpose-specific data products. Treat each share and recipient as an explicit contract, not an informal file transfer.
