# Databricks notebook source
# MAGIC %md
# MAGIC # Chapter 27.1 — Billing System Tables and Cost Attribution
# MAGIC
# MAGIC This notebook establishes a practical FinOps data foundation for GlobalMart.
# MAGIC It analyses billable usage, attributes consumption to workloads and owners,
# MAGIC and prepares datasets for showback and cost-management dashboards.
# MAGIC
# MAGIC **Important:** system-table availability, permissions and populated metadata
# MAGIC vary by cloud, region, product and feature. Validate the schema in your account.

# COMMAND ----------
# MAGIC %md
# MAGIC ## 1. FinOps data model
# MAGIC
# MAGIC A useful cost model connects usage records to products, owners, cost centres,
# MAGIC environments, workloads and outcomes. Keep raw billing facts immutable and
# MAGIC build curated allocation views separately.

# COMMAND ----------
# MAGIC %md
# MAGIC ## 2. Inspect billable usage
# MAGIC
# MAGIC `system.billing.usage` is the primary account-level usage source. It records
# MAGIC DBU usage quantities and attributes such as SKU, usage interval, workspace,
# MAGIC product, identity, resource metadata and custom tags.

# COMMAND ----------
# MAGIC %sql
# MAGIC SELECT
# MAGIC   usage_date,
# MAGIC   workspace_id,
# MAGIC   sku_name,
# MAGIC   billing_origin_product,
# MAGIC   usage_unit,
# MAGIC   SUM(usage_quantity) AS usage_quantity
# MAGIC FROM system.billing.usage
# MAGIC WHERE usage_date >= date_sub(current_date(), 30)
# MAGIC GROUP BY usage_date, workspace_id, sku_name, billing_origin_product, usage_unit
# MAGIC ORDER BY usage_date DESC, usage_quantity DESC;

# COMMAND ----------
# MAGIC %md
# MAGIC ## 3. Monthly usage by product and SKU
# MAGIC
# MAGIC Usage quantity is not a currency amount. It is generally a DBU quantity for
# MAGIC DBU-billed products, but always inspect `usage_unit` and SKU semantics.

# COMMAND ----------
# MAGIC %sql
# MAGIC SELECT
# MAGIC   date_trunc('MONTH', usage_date) AS usage_month,
# MAGIC   billing_origin_product,
# MAGIC   sku_name,
# MAGIC   usage_unit,
# MAGIC   SUM(usage_quantity) AS total_usage
# MAGIC FROM system.billing.usage
# MAGIC WHERE usage_date >= add_months(date_trunc('MONTH', current_date()), -6)
# MAGIC GROUP BY ALL
# MAGIC ORDER BY usage_month DESC, total_usage DESC;

# COMMAND ----------
# MAGIC %md
# MAGIC ## 4. Attribute usage with custom tags
# MAGIC
# MAGIC Apply a consistent vocabulary such as cost_center, business_unit, product,
# MAGIC environment, owner and workload. Tags must be applied before usage occurs;
# MAGIC historical records do not gain tags retroactively.

# COMMAND ----------
# MAGIC %sql
# MAGIC SELECT
# MAGIC   usage_date,
# MAGIC   custom_tags['cost_center'] AS cost_center,
# MAGIC   custom_tags['business_unit'] AS business_unit,
# MAGIC   custom_tags['product'] AS product,
# MAGIC   custom_tags['environment'] AS environment,
# MAGIC   custom_tags['owner'] AS owner,
# MAGIC   billing_origin_product,
# MAGIC   sku_name,
# MAGIC   SUM(usage_quantity) AS usage_quantity
# MAGIC FROM system.billing.usage
# MAGIC WHERE usage_date >= date_sub(current_date(), 30)
# MAGIC GROUP BY ALL
# MAGIC ORDER BY usage_date DESC, usage_quantity DESC;

# COMMAND ----------
# MAGIC %md
# MAGIC ## 5. Inspect identities and workload metadata
# MAGIC
# MAGIC The metadata fields are structs and can be populated differently by workload.
# MAGIC Do not assume every usage record has a job, cluster, warehouse or endpoint ID.

# COMMAND ----------
# MAGIC %sql
# MAGIC SELECT
# MAGIC   billing_origin_product,
# MAGIC   sku_name,
# MAGIC   identity_metadata.run_as AS run_as_identity,
# MAGIC   identity_metadata.owned_by AS resource_owner,
# MAGIC   usage_metadata.job_id AS job_id,
# MAGIC   usage_metadata.job_run_id AS job_run_id,
# MAGIC   usage_metadata.cluster_id AS cluster_id,
# MAGIC   usage_metadata.warehouse_id AS warehouse_id,
# MAGIC   usage_metadata.endpoint_name AS endpoint_name,
# MAGIC   SUM(usage_quantity) AS usage_quantity
# MAGIC FROM system.billing.usage
# MAGIC WHERE usage_date >= date_sub(current_date(), 30)
# MAGIC GROUP BY ALL
# MAGIC ORDER BY usage_quantity DESC;

# COMMAND ----------
# MAGIC %md
# MAGIC ## 6. Usage corrections and record types
# MAGIC
# MAGIC Billing usage can receive correction records. For auditable reporting, inspect
# MAGIC the record type fields in your current schema and follow the current billing
# MAGIC system-table guidance. Do not blindly sum original and correction rows without
# MAGIC understanding the record semantics.

# COMMAND ----------
# MAGIC %sql
# MAGIC DESCRIBE TABLE system.billing.usage;

# COMMAND ----------
# MAGIC %md
# MAGIC ## 7. Published list-price reference
# MAGIC
# MAGIC The list-price table stores SKU price history. A price join must match the
# MAGIC effective time window and relevant cloud/contract dimensions available in
# MAGIC your schema. The example below is a template, not a statement of negotiated
# MAGIC enterprise rates or final invoice cost.

# COMMAND ----------
# MAGIC %sql
# MAGIC DESCRIBE TABLE system.billing.list_prices;

# COMMAND ----------
# MAGIC %md
# MAGIC ### Illustrative price-window join
# MAGIC
# MAGIC Review the current list_prices schema before adapting this query. Price
# MAGIC records can have effective start/end timestamps and may include currency,
# MAGIC pricing dimensions and usage unit. Confirm the appropriate join keys.

# COMMAND ----------
# MAGIC %sql
# MAGIC -- Template: adapt pricing dimensions and currency to your account schema.
# MAGIC SELECT
# MAGIC   u.usage_date,
# MAGIC   u.workspace_id,
# MAGIC   u.sku_name,
# MAGIC   u.usage_unit,
# MAGIC   SUM(u.usage_quantity) AS usage_quantity,
# MAGIC   MAX(p.pricing.default) AS illustrative_list_price
# MAGIC FROM system.billing.usage u
# MAGIC LEFT JOIN system.billing.list_prices p
# MAGIC   ON u.sku_name = p.sku_name
# MAGIC  AND u.usage_unit = p.pricing_unit
# MAGIC  AND u.usage_start_time >= p.price_start_time
# MAGIC  AND (p.price_end_time IS NULL OR u.usage_start_time < p.price_end_time)
# MAGIC WHERE u.usage_date >= date_sub(current_date(), 30)
# MAGIC GROUP BY u.usage_date, u.workspace_id, u.sku_name, u.usage_unit;

# COMMAND ----------
# MAGIC %md
# MAGIC **Pricing caution:** the preceding query is a schema-adaptation exercise.
# MAGIC Verify exact column names and price dimensions in your cloud/account. For a
# MAGIC production estimate, calculate usage multiplied by the matched price at the
# MAGIC record grain before aggregation. Reconcile with discounts, commitments,
# MAGIC currency conversion, cloud infrastructure charges and the invoice.

# COMMAND ----------
# MAGIC %md
# MAGIC ## 8. Cost allocation model
# MAGIC
# MAGIC Create a governed mapping for missing or legacy tags. Avoid silently assigning
# MAGIC unknown workloads to a business unit; expose an UNALLOCATED bucket.

# COMMAND ----------
# MAGIC %sql
# MAGIC CREATE OR REPLACE TEMP VIEW globalmart_usage_allocation AS
# MAGIC SELECT
# MAGIC   usage_date,
# MAGIC   workspace_id,
# MAGIC   sku_name,
# MAGIC   billing_origin_product,
# MAGIC   usage_quantity,
# MAGIC   COALESCE(custom_tags['cost_center'], 'UNALLOCATED') AS cost_center,
# MAGIC   COALESCE(custom_tags['business_unit'], 'UNALLOCATED') AS business_unit,
# MAGIC   COALESCE(custom_tags['product'], 'UNALLOCATED') AS product,
# MAGIC   COALESCE(custom_tags['environment'], 'UNALLOCATED') AS environment,
# MAGIC   COALESCE(custom_tags['owner'], 'UNASSIGNED') AS owner
# MAGIC FROM system.billing.usage;

# COMMAND ----------
# MAGIC %sql
# MAGIC SELECT
# MAGIC   business_unit,
# MAGIC   product,
# MAGIC   environment,
# MAGIC   SUM(usage_quantity) AS usage_quantity
# MAGIC FROM globalmart_usage_allocation
# MAGIC WHERE usage_date >= date_sub(current_date(), 30)
# MAGIC GROUP BY ALL
# MAGIC ORDER BY usage_quantity DESC;

# COMMAND ----------
# MAGIC %md
# MAGIC ## 9. SQL warehouse cost and query context
# MAGIC
# MAGIC Use query history and warehouse events to explain cost drivers such as long
# MAGIC runtimes, concurrency, repeated queries and idle warehouse time. Access and
# MAGIC retention depend on system-table configuration.

# COMMAND ----------
# MAGIC %sql
# MAGIC SELECT
# MAGIC   statement_id,
# MAGIC   executed_by,
# MAGIC   warehouse_id,
# MAGIC   start_time,
# MAGIC   end_time,
# MAGIC   total_duration_ms,
# MAGIC   execution_status,
# MAGIC   statement_type
# MAGIC FROM system.query.history
# MAGIC WHERE start_time >= current_timestamp() - INTERVAL 7 DAYS
# MAGIC ORDER BY total_duration_ms DESC
# MAGIC LIMIT 100;

# COMMAND ----------
# MAGIC %md
# MAGIC ## 10. FinOps dashboard measures
# MAGIC
# MAGIC Recommended dashboard tiles:
# MAGIC - usage trend by product, SKU, workspace and environment;
# MAGIC - spend/usage by cost centre, owner and business product;
# MAGIC - top jobs, warehouses and endpoints by consumption;
# MAGIC - tagged versus unallocated usage;
# MAGIC - month-to-date usage versus budget;
# MAGIC - week-over-week growth and unusual changes;
# MAGIC - unit cost per pipeline run or business transaction.
# MAGIC
# MAGIC **Remember:** usage dashboards show consumption. They are not a substitute
# MAGIC for contract-aware financial reconciliation.
