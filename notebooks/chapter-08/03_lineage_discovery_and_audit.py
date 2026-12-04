# Databricks notebook source
# MAGIC %md
# MAGIC # Chapter 08 — Lineage, Discovery, and Auditability
# MAGIC
# MAGIC **Notebook 3: Discover governed assets and review operational evidence**
# MAGIC
# MAGIC System-table availability and metadata visibility depend on account configuration, cloud, region, and privileges. Treat the queries as discovery templates.

# COMMAND ----------

# MAGIC %md
# MAGIC ## 1. Discover catalogs and schemas

# COMMAND ----------

# MAGIC %sql
# MAGIC SHOW CATALOGS

# COMMAND ----------

# MAGIC %sql
# MAGIC -- Replace with a catalog you are authorised to inspect.
# MAGIC -- SHOW SCHEMAS IN gm_ch08_dev;

# COMMAND ----------

# MAGIC %md
# MAGIC ## 2. Discover tables through information_schema
# MAGIC
# MAGIC Unity Catalog information schema views provide metadata scoped to the catalog. Visibility is subject to the caller's privileges.

# COMMAND ----------

# MAGIC %sql
# MAGIC -- SELECT table_catalog, table_schema, table_name, table_type
# MAGIC -- FROM gm_ch08_dev.information_schema.tables
# MAGIC -- ORDER BY table_schema, table_name;

# COMMAND ----------

# MAGIC %md
# MAGIC ## 3. Inspect columns and comments

# COMMAND ----------

# MAGIC %sql
# MAGIC -- SELECT table_schema, table_name, column_name, data_type, comment
# MAGIC -- FROM gm_ch08_dev.information_schema.columns
# MAGIC -- WHERE table_schema = 'lakehouse'
# MAGIC -- ORDER BY table_name, ordinal_position;

# COMMAND ----------

# MAGIC %md
# MAGIC ## 4. Inspect privileges
# MAGIC
# MAGIC Information schema privilege views can help review grants visible to the current principal. For a full access review, combine these with group membership, object ownership, workspace permissions, and identity-provider records.

# COMMAND ----------

# MAGIC %sql
# MAGIC -- SELECT *
# MAGIC -- FROM gm_ch08_dev.information_schema.table_privileges
# MAGIC -- WHERE table_schema = 'lakehouse'
# MAGIC -- ORDER BY table_name, grantee, privilege_type;

# COMMAND ----------

# MAGIC %md
# MAGIC ## 5. Explore lineage system tables
# MAGIC
# MAGIC Unity Catalog captures lineage for supported workloads and assets. The following query is illustrative; system-table schemas and lineage coverage may differ by account and workload.

# COMMAND ----------

# MAGIC %sql
# MAGIC -- SELECT *
# MAGIC -- FROM system.access.table_lineage
# MAGIC -- WHERE event_time >= current_timestamp() - INTERVAL 7 DAYS
# MAGIC -- ORDER BY event_time DESC
# MAGIC -- LIMIT 100;

# COMMAND ----------

# MAGIC %md
# MAGIC ## 6. Explore audit events
# MAGIC
# MAGIC Audit logs provide evidence of platform actions. Apply an appropriate time filter and restrict access to audit data because it can contain sensitive operational metadata.

# COMMAND ----------

# MAGIC %sql
# MAGIC -- SELECT
# MAGIC --   event_time,
# MAGIC --   service_name,
# MAGIC --   action_name,
# MAGIC --   user_identity.email AS actor
# MAGIC -- FROM system.access.audit
# MAGIC -- WHERE event_time >= current_timestamp() - INTERVAL 7 DAYS
# MAGIC -- ORDER BY event_time DESC
# MAGIC -- LIMIT 200;

# COMMAND ----------

# MAGIC %md
# MAGIC ## 7. Operational governance scorecard
# MAGIC
# MAGIC Build a recurring review around:
# MAGIC - Catalog and schema ownership.
# MAGIC - Tables without descriptions or data owners.
# MAGIC - Broad or stale grants.
# MAGIC - Sensitive columns without classification or masking.
# MAGIC - External locations and storage credentials nearing review.
# MAGIC - Lineage gaps for critical data products.
# MAGIC - Pipeline identities with unused privileges.
# MAGIC - Audit events that indicate unusual access or administrative changes.
# MAGIC
# MAGIC ## Checkpoint
# MAGIC
# MAGIC You have explored the metadata and system-table surfaces used to discover assets, review lineage, and support governance audits.
