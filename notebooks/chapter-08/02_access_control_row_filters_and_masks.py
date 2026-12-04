# Databricks notebook source
# MAGIC %md
# MAGIC # Chapter 08 — Access Control and Fine-Grained Governance
# MAGIC
# MAGIC **Notebook 2: Least privilege, grants, row filters, and column masks**
# MAGIC
# MAGIC The statements below are templates. Review principals, object names, and policy logic with your security team before applying them.

# COMMAND ----------

# MAGIC %md
# MAGIC ## 1. Governance design principles
# MAGIC
# MAGIC - Grant privileges to groups and service principals, not individual users wherever practical.
# MAGIC - Separate human interactive access from workload identities.
# MAGIC - Prefer narrowly scoped grants and avoid broad privileges such as ownership or ALL PRIVILEGES for routine consumers.
# MAGIC - Review inherited privileges and ownership paths.
# MAGIC - Revoke access when a role or workload no longer requires it.

# COMMAND ----------

# MAGIC %md
# MAGIC ## 2. Example role model
# MAGIC
# MAGIC | Group / identity | Intended responsibility |
# MAGIC |---|---|
# MAGIC | gm_data_engineers | Build and maintain approved data pipelines |
# MAGIC | gm_analysts | Read curated Gold data products |
# MAGIC | gm_data_stewards | Manage definitions, quality and metadata |
# MAGIC | gm_pipeline_sp | Run automated ingestion and transformation jobs |
# MAGIC
# MAGIC Use your organisation's identity-management process to create and manage these principals.

# COMMAND ----------

# MAGIC %md
# MAGIC ## 3. Example grants
# MAGIC
# MAGIC Run only after replacing the example catalog, schema, and group names with existing approved objects and principals.

# COMMAND ----------

# MAGIC %sql
# MAGIC -- Grant discovery and read access to a curated data product:
# MAGIC -- GRANT USE CATALOG ON CATALOG gm_ch08_dev TO `gm_analysts`;
# MAGIC -- GRANT USE SCHEMA ON SCHEMA gm_ch08_dev.lakehouse TO `gm_analysts`;
# MAGIC -- GRANT SELECT ON TABLE gm_ch08_dev.lakehouse.customer_summary TO `gm_analysts`;
# MAGIC
# MAGIC -- A pipeline identity may need narrowly scoped write permissions:
# MAGIC -- GRANT USE CATALOG ON CATALOG gm_ch08_dev TO `gm_pipeline_sp`;
# MAGIC -- GRANT USE SCHEMA ON SCHEMA gm_ch08_dev.lakehouse TO `gm_pipeline_sp`;
# MAGIC -- GRANT MODIFY ON TABLE gm_ch08_dev.lakehouse.customer_summary TO `gm_pipeline_sp`;

# COMMAND ----------

# MAGIC %md
# MAGIC ## 4. Review effective grants
# MAGIC
# MAGIC SHOW GRANTS is useful for reviewing direct grants. Also review group membership, ownership, inherited permissions, and workspace-level permissions through the appropriate administrative interfaces.

# COMMAND ----------

# MAGIC %sql
# MAGIC -- SHOW GRANTS ON CATALOG gm_ch08_dev;
# MAGIC -- SHOW GRANTS ON SCHEMA gm_ch08_dev.lakehouse;
# MAGIC -- SHOW GRANTS ON TABLE gm_ch08_dev.lakehouse.customer_summary;

# COMMAND ----------

# MAGIC %md
# MAGIC ## 5. Row filters
# MAGIC
# MAGIC Row filters restrict which rows a principal can see. The following SQL illustrates a region-based policy. The mapping table and identity-to-region rules must be controlled and maintained by the data governance team.

# COMMAND ----------

# MAGIC %sql
# MAGIC -- CREATE OR REPLACE FUNCTION gm_ch08_dev.lakehouse.region_filter(row_region STRING)
# MAGIC -- RETURN
# MAGIC --   is_account_group_member('gm_global_data_admin')
# MAGIC --   OR EXISTS (
# MAGIC --     SELECT 1
# MAGIC --     FROM gm_ch08_dev.lakehouse.user_region_access a
# MAGIC --     WHERE lower(a.user_name) = lower(current_user())
# MAGIC --       AND a.region = row_region
# MAGIC --   );

# COMMAND ----------

# MAGIC %md
# MAGIC Attach the function to a table only after validating the policy and its behaviour for every role.

# COMMAND ----------

# MAGIC %sql
# MAGIC -- ALTER TABLE gm_ch08_dev.lakehouse.customer_summary
# MAGIC -- SET ROW FILTER gm_ch08_dev.lakehouse.region_filter ON (region);

# COMMAND ----------

# MAGIC %md
# MAGIC ## 6. Column masks
# MAGIC
# MAGIC Column masks protect sensitive attributes while allowing users to access non-sensitive fields. Example policy: expose a customer identifier only to an approved group, otherwise return a masked representation.

# COMMAND ----------

# MAGIC %sql
# MAGIC -- CREATE OR REPLACE FUNCTION gm_ch08_dev.lakehouse.mask_customer_id(customer_id BIGINT)
# MAGIC -- RETURN CASE
# MAGIC --   WHEN is_account_group_member('gm_customer_data_admin') THEN customer_id
# MAGIC --   ELSE CAST(NULL AS BIGINT)
# MAGIC -- END;

# COMMAND ----------

# MAGIC %sql
# MAGIC -- ALTER TABLE gm_ch08_dev.lakehouse.customer_summary
# MAGIC -- ALTER COLUMN customer_id
# MAGIC -- SET MASK gm_ch08_dev.lakehouse.mask_customer_id;

# COMMAND ----------

# MAGIC %md
# MAGIC ## 7. Policy validation checklist
# MAGIC
# MAGIC 1. Test with an administrator, analyst, engineer, and pipeline identity.
# MAGIC 2. Verify allowed and denied rows for every region.
# MAGIC 3. Verify masked values for both direct queries and downstream views.
# MAGIC 4. Test joins, aggregates, exports, and BI access paths.
# MAGIC 5. Confirm that policy functions and mapping tables cannot be modified by consumers.
# MAGIC 6. Record policy owner, purpose, approval, test evidence, and review date.
# MAGIC
# MAGIC ## Checkpoint
# MAGIC
# MAGIC You have a least-privilege role model and policy templates for table grants, row-level filtering, and column masking.
