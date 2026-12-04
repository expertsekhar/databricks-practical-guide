# Databricks notebook source
# MAGIC %md
# MAGIC # Chapter 08 — Unity Catalog and Storage Governance
# MAGIC
# MAGIC **Notebook 1: Explore the governed object hierarchy**
# MAGIC
# MAGIC This notebook uses SQL-first examples. Catalog and schema creation may require elevated privileges. Use an approved development catalog if you do not have permission to create one.

# COMMAND ----------

# MAGIC %md
# MAGIC ## 1. Inspect the current execution context

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT
# MAGIC   current_user() AS current_user,
# MAGIC   current_catalog() AS current_catalog,
# MAGIC   current_schema() AS current_schema

# COMMAND ----------

# MAGIC %md
# MAGIC ## 2. Understand the Unity Catalog hierarchy
# MAGIC
# MAGIC A metastore is the top-level governance container attached to workspaces. Within it, catalogs contain schemas; schemas contain tables, views, volumes, functions, and models. Workspace bindings can restrict which workspaces may access a catalog.

# COMMAND ----------

# MAGIC %sql
# MAGIC SHOW CATALOGS

# COMMAND ----------

# MAGIC %md
# MAGIC ## 3. Create a development catalog and schema (optional)
# MAGIC
# MAGIC Uncomment and run only if you have CREATE CATALOG and CREATE SCHEMA privileges and the naming convention has been approved.

# COMMAND ----------

# MAGIC %sql
# MAGIC -- CREATE CATALOG IF NOT EXISTS gm_ch08_dev
# MAGIC -- COMMENT 'GlobalMart Chapter 08 learning catalog';

# COMMAND ----------

# MAGIC %sql
# MAGIC -- CREATE SCHEMA IF NOT EXISTS gm_ch08_dev.lakehouse
# MAGIC -- COMMENT 'Governed learning schema for GlobalMart';

# COMMAND ----------

# MAGIC %md
# MAGIC ## 4. Set the current namespace (optional)

# COMMAND ----------

# MAGIC %sql
# MAGIC -- USE CATALOG gm_ch08_dev;
# MAGIC -- USE SCHEMA lakehouse;

# COMMAND ----------

# MAGIC %md
# MAGIC ## 5. Create a managed Delta table
# MAGIC
# MAGIC A managed table has its data lifecycle managed by the platform. Unity Catalog manages the table metadata and storage lifecycle. The exact managed storage location is controlled by the metastore/catalog/schema configuration.

# COMMAND ----------

# MAGIC %sql
# MAGIC -- CREATE OR REPLACE TABLE gm_ch08_dev.lakehouse.customer_summary (
# MAGIC --   customer_id BIGINT,
# MAGIC --   customer_name STRING,
# MAGIC --   region STRING,
# MAGIC --   lifetime_value DECIMAL(18,2)
# MAGIC -- )
# MAGIC -- USING DELTA;

# COMMAND ----------

# MAGIC %md
# MAGIC ## 6. External table pattern
# MAGIC
# MAGIC An external table references data stored at a governed external location. The location must be backed by a storage credential and external location configured by an authorised administrator. Do not paste cloud access keys into notebooks.

# COMMAND ----------

# MAGIC %sql
# MAGIC -- Example only: replace the URI with an approved path under a configured external location.
# MAGIC -- CREATE TABLE gm_ch08_dev.lakehouse.external_customer_snapshot (
# MAGIC --   customer_id BIGINT,
# MAGIC --   customer_name STRING
# MAGIC -- )
# MAGIC -- USING DELTA
# MAGIC -- LOCATION 's3://<approved-bucket>/<approved-prefix>/customer_snapshot';

# COMMAND ---------- ----------

# MAGIC %md
# MAGIC ## 7. Inspect schemas and tables

# COMMAND ----------

# MAGIC %sql
# MAGIC -- SHOW SCHEMAS IN gm_ch08_dev;
# MAGIC -- SHOW TABLES IN gm_ch08_dev.lakehouse;
# MAGIC -- DESCRIBE EXTENDED gm_ch08_dev.lakehouse.customer_summary;

# COMMAND ----------

# MAGIC %md
# MAGIC ## 8. Design guidance
# MAGIC
# MAGIC - Separate production, test, and development environments using a deliberate combination of catalogs, workspaces, and deployment controls.
# MAGIC - Use catalogs to represent governed domains or environments; use schemas to organise data products and teams.
# MAGIC - Prefer managed tables unless external storage ownership or interoperability requirements justify external tables.
# MAGIC - Use volumes for governed non-tabular files rather than treating cloud paths as ungoverned shared folders.
# MAGIC - Use storage credentials and external locations to delegate scoped storage access.
# MAGIC - Apply workspace-catalog bindings where workspace isolation is required.
# MAGIC
# MAGIC ## Checkpoint
# MAGIC
# MAGIC You have reviewed the Unity Catalog hierarchy and the managed/external table patterns. The creation statements are intentionally commented because they require environment-specific privileges and approved storage configuration.
