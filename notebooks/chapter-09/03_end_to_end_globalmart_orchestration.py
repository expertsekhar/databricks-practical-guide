# Databricks notebook source
# MAGIC %md
# MAGIC # Chapter 9.3 — End-to-End GlobalMart Orchestration
# MAGIC
# MAGIC This notebook is the operational design for a daily GlobalMart lakehouse workflow. It can be used as a quality-gate notebook after the Bronze, Silver and Gold tasks, or adapted into a standalone runbook. The actual production task graph should be configured as a Databricks Workflow.

# COMMAND ----------

# MAGIC %md
# MAGIC ## 1. Define the business contract
# MAGIC
# MAGIC The workflow publishes daily sales data for reporting. A successful run means:
# MAGIC
# MAGIC - The expected business date was processed.
# MAGIC - The Gold target exists and is readable.
# MAGIC - Required business keys are present.
# MAGIC - No disallowed duplicate keys remain in the published slice.
# MAGIC - Freshness and volume checks are within agreed thresholds.
# MAGIC
# MAGIC Replace the example table names and thresholds with the contracts defined by your data product owners.

# COMMAND ----------

from datetime import date, datetime, timezone

try:
    dbutils.widgets.text("run_date", "", "Business date (YYYY-MM-DD)")
    run_date = dbutils.widgets.get("run_date").strip()
except Exception:
    run_date = ""

if not run_date:
    run_date = date.today().isoformat()

business_date = date.fromisoformat(run_date)
print(f"GlobalMart orchestration quality gate for {business_date.isoformat()}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 2. Quality-gate implementation template
# MAGIC
# MAGIC The checks below are intentionally parameterised. Enable them after the target table has been created by the earlier chapter notebooks and after the table contract is agreed.

# COMMAND ----------

# Example configuration; align these values with your Unity Catalog objects.
gold_table = "globalmart_gold.daily_sales"
minimum_daily_rows = 1
required_columns = {"business_date", "store_id", "net_sales"}

# COMMAND ----------

# Uncomment after the Gold table exists and the run_date column is a DATE or ISO date string.
#
# if not spark.catalog.tableExists(gold_table):
#     raise RuntimeError(f"Expected Gold table does not exist: {gold_table}")
#
# gold_df = spark.table(gold_table)
# missing_columns = required_columns - set(gold_df.columns)
# if missing_columns:
#     raise RuntimeError(f"Gold table is missing required columns: {sorted(missing_columns)}")
#
# daily_df = gold_df.filter(F.col("business_date") == F.lit(business_date))
# row_count = daily_df.count()
# if row_count < minimum_daily_rows:
#     raise RuntimeError(
#         f"Quality gate failed: {row_count} rows for {business_date}; "
#         f"minimum is {minimum_daily_rows}"
#     )
#
# null_key_count = daily_df.filter(
#     F.col("store_id").isNull() | F.col("business_date").isNull()
# ).count()
# if null_key_count:
#     raise RuntimeError(f"Quality gate failed: {null_key_count} rows have null business keys")
#
# duplicate_count = (
#     daily_df.groupBy("business_date", "store_id")
#     .count()
#     .filter(F.col("count") > 1)
#     .count()
# )
# if duplicate_count:
#     raise RuntimeError(f"Quality gate failed: {duplicate_count} duplicate date/store groups")
#
# print(f"Quality gate passed: {row_count} rows for {business_date}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 3. Publish task values for downstream notification
# MAGIC
# MAGIC A downstream notification task can consume a small summary. Publish values only after all checks have passed. Task values are metadata, not a replacement for a durable audit table.

# COMMAND ----------

# Example, after the checks above have populated row_count:
# dbutils.jobs.taskValues.set(key="quality_status", value="PASSED")
# dbutils.jobs.taskValues.set(key="business_date", value=business_date.isoformat())
# dbutils.jobs.taskValues.set(key="published_rows", value=int(row_count))

# COMMAND ----------

# MAGIC %md
# MAGIC ## 4. Operational runbook
# MAGIC
# MAGIC | Situation | Operator action |
# MAGIC |---|---|
# MAGIC | Bronze task fails before writing | Inspect source connectivity and ingestion logs; rerun after correction |
# MAGIC | Bronze task writes but reports failure | Check checkpoint/manifest and make the rerun idempotent |
# MAGIC | Silver validation quarantines records | Review quarantine metrics and data-owner thresholds |
# MAGIC | Gold task fails during MERGE | Inspect source version ordering and target state before retry |
# MAGIC | Quality gate fails | Do not notify consumers of success; investigate freshness, volume and business-key checks |
# MAGIC | Workflow overlaps with previous run | Check concurrency policy and whether the target supports concurrent writers |
# MAGIC
# MAGIC Never manually mark a run successful merely to clear an alert. Record the remediation and rerun or perform a controlled backfill.

# COMMAND ----------

# MAGIC %md
# MAGIC ## 5. Backfills and replay
# MAGIC
# MAGIC Backfills should use an explicit business-date parameter and a bounded date range. Decide whether the pipeline is:
# MAGIC
# MAGIC - **Replace-by-partition:** recompute and replace a complete date partition.
# MAGIC - **Merge-by-key:** apply deterministic inserts and updates by business key.
# MAGIC - **Append-only:** append only when the source guarantees unique event identity and replay is deduplicated.
# MAGIC
# MAGIC Persist the requested date range and code version in an operational audit table. Limit parallel backfill runs to protect upstream systems and shared compute.

# COMMAND ----------

# MAGIC %md
# MAGIC ## 6. CI/CD and environment promotion
# MAGIC
# MAGIC Keep source code, workflow definitions and environment configuration under version control. A practical promotion path is:
# MAGIC
# MAGIC 1. Validate notebooks and unit tests in development.
# MAGIC 2. Deploy a workflow definition with environment-specific parameters.
# MAGIC 3. Run integration tests against controlled test data.
# MAGIC 4. Require approval before production schedule activation.
# MAGIC 5. Monitor the first production runs and retain a rollback path.
# MAGIC
# MAGIC Databricks Asset Bundles or an organisation-approved deployment process can manage Jobs/Workflows as code. Keep secrets outside source control.

# COMMAND ----------

# MAGIC %md
# MAGIC ## 7. Final production readiness checklist
# MAGIC
# MAGIC - [ ] Data contracts and quality thresholds have named owners.
# MAGIC - [ ] Workflow dependencies are explicit and minimal.
# MAGIC - [ ] All writes tolerate retries or have a documented recovery plan.
# MAGIC - [ ] Job parameters support controlled backfills.
# MAGIC - [ ] Schedule timezone and daylight-saving behaviour are understood.
# MAGIC - [ ] Concurrency and timeout policies are reviewed.
# MAGIC - [ ] Failure and duration alerts are tested.
# MAGIC - [ ] Run history and audit evidence are retained appropriately.
# MAGIC - [ ] Deployment and rollback are documented.
# MAGIC - [ ] Business consumers are notified only after the quality gate passes.
