# Databricks notebook source
# MAGIC %md
# MAGIC # Chapter 20.3 — BI Connectivity, Performance and Governance
# MAGIC
# MAGIC Connect BI tools to Databricks SQL while preserving identity, access controls and operational visibility.

# COMMAND ----------
from pyspark.sql import functions as F

# COMMAND ----------
# MAGIC %md
# MAGIC ## 1. BI connectivity architecture
# MAGIC
# MAGIC A typical BI connection uses the Databricks SQL connector/driver or a supported partner integration. The client connects to a SQL warehouse using a server hostname, HTTP path and approved authentication method. Unity Catalog continues to enforce data permissions.

# COMMAND ----------
# MAGIC %md
# MAGIC ## 2. Connection configuration template
# MAGIC
# MAGIC Do not store personal access tokens or passwords in source code. Prefer OAuth or service-principal authentication where supported by the client and organizational policy. Retrieve secrets from an approved secret manager.

# COMMAND ----------
# MAGIC %md
# MAGIC Example Python connector pattern. Install and pin databricks-sql-connector in an approved runtime. Supply credentials securely at runtime.

# COMMAND ----------
# MAGIC %python
# MAGIC # from databricks import sql
# MAGIC # with sql.connect(
# MAGIC #     server_hostname="<workspace-hostname>",
# MAGIC #     http_path="<warehouse-http-path>",
# MAGIC #     access_token=secure_token
# MAGIC # ) as connection:
# MAGIC #     with connection.cursor() as cursor:
# MAGIC #         cursor.execute("SELECT current_user(), current_catalog()")
# MAGIC #         print(cursor.fetchall())

# COMMAND ----------
# MAGIC %md
# MAGIC ## 3. BI integration checklist
# MAGIC - Confirm the SQL warehouse is available to intended identities.
# MAGIC - Grant only required catalog, schema and object privileges.
# MAGIC - Use approved OAuth/service-principal or secret-management patterns.
# MAGIC - Verify network access, private connectivity and IP restrictions where required.
# MAGIC - Set query timeout and concurrency expectations.
# MAGIC - Document refresh schedules, owners and support escalation.
# MAGIC - Test access as the actual BI identity, not only as an administrator.

# COMMAND ----------
# MAGIC %md
# MAGIC ## 4. Query performance diagnostic framework
# MAGIC Use query profiles and warehouse monitoring to identify:
# MAGIC - Scan volume and files read.
# MAGIC - Partition pruning and data skipping effectiveness.
# MAGIC - Join strategy, shuffle and skew.
# MAGIC - Spilling, memory pressure and long-running operators.
# MAGIC - Warehouse queueing and concurrency.
# MAGIC - Repeated dashboard queries and opportunities for aggregate datasets.

# COMMAND ----------
# MAGIC %md
# MAGIC ## 5. Simulated query workload inventory

# COMMAND ----------
workloads = [
    ("Executive KPI dashboard","Interactive","High","Daily aggregates","Business Intelligence"),
    ("Finance close reporting","Scheduled","Medium","Monthly curated facts","Finance Analytics"),
    ("Ad hoc analyst exploration","Interactive","Variable","Curated Gold tables","Analytics Community"),
]
display(spark.createDataFrame(workloads,["workload","pattern","concurrency","data_layer","owner"]))

# COMMAND ----------
# MAGIC %md
# MAGIC ## 6. Cost and reliability controls
# MAGIC - Right-size warehouse compute based on observed query profiles.
# MAGIC - Configure auto-stop and scaling to match demand.
# MAGIC - Isolate critical and exploratory workloads when contention is material.
# MAGIC - Track query duration, failure rate, queue time and cost allocation.
# MAGIC - Review unused dashboards, stale schedules and inefficient refresh patterns.
# MAGIC - Define service-level objectives for critical business reporting.

# COMMAND ----------
# MAGIC %md
# MAGIC ## 7. Semantic consistency and governance
# MAGIC
# MAGIC Establish a governed metric layer: metric name, definition, grain, dimensions, filters, owner, freshness and source lineage. Reconcile critical KPIs across Databricks SQL, BI semantic models and finance-approved reports.

# COMMAND ----------
# MAGIC %md
# MAGIC ## Key takeaways
# MAGIC BI tools should consume governed lakehouse data through supported SQL connectivity. Identity, Unity Catalog grants, metric definitions, query profiles and warehouse cost controls together provide a reliable analytics service.
