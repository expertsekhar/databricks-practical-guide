# Databricks notebook source
# MAGIC %md
# MAGIC # Chapter 27.3 — Budgets, Capacity Planning and FinOps Governance
# MAGIC
# MAGIC This notebook turns usage data into an operating model: budgets, alerts,
# MAGIC forecasts, ownership, optimisation backlogs and business-value reporting.

# COMMAND ----------
# MAGIC %md
# MAGIC ## 1. Establish budget dimensions
# MAGIC
# MAGIC A useful budget hierarchy can include account, workspace, business unit,
# MAGIC product, environment and workload. Avoid creating so many overlapping budgets
# MAGIC that owners cannot interpret alerts. Align each budget to a named owner.

# COMMAND ----------
from pyspark.sql import functions as F
from pyspark.sql import types as T
from decimal import Decimal

budget_schema = T.StructType([
    T.StructField("cost_center", T.StringType(), False),
    T.StructField("product", T.StringType(), False),
    T.StructField("monthly_budget", T.DecimalType(14, 2), False),
    T.StructField("owner", T.StringType(), False),
])
budget_rows = [
    ("CC-RETAIL", "Retail Analytics", Decimal("12000.00"), "Retail Data"),
    ("CC-SUPPLY", "Supply Chain", Decimal("9000.00"), "Supply Chain IT"),
    ("CC-AI", "AI Applications", Decimal("15000.00"), "AI Platform"),
]
budgets = spark.createDataFrame(budget_rows, budget_schema)
display(budgets)

# COMMAND ----------
# MAGIC %md
# MAGIC ## 2. Monthly allocation example
# MAGIC
# MAGIC The following synthetic data demonstrates budget variance calculations.
# MAGIC Replace it with a governed aggregation of system.billing.usage and a
# MAGIC contract-aware cost model before using it for financial reporting.

# COMMAND ----------
actual_schema = T.StructType([
    T.StructField("cost_center", T.StringType(), False),
    T.StructField("product", T.StringType(), False),
    T.StructField("month_to_date_cost", T.DecimalType(14, 2), False),
])
actual_rows = [
    ("CC-RETAIL", "Retail Analytics", Decimal("8450.00")),
    ("CC-SUPPLY", "Supply Chain", Decimal("9700.00")),
    ("CC-AI", "AI Applications", Decimal("11200.00")),
]
actuals = spark.createDataFrame(actual_rows, actual_schema)

# COMMAND ----------
comparison = (
    budgets.join(actuals, ["cost_center", "product"], "left")
    .fillna({"month_to_date_cost": 0})
    .withColumn("remaining_budget",
                F.col("monthly_budget") - F.col("month_to_date_cost"))
    .withColumn("utilisation_pct",
                F.when(F.col("monthly_budget") > 0,
                       F.col("month_to_date_cost") / F.col("monthly_budget") * 100))
    .withColumn(
        "status",
        F.when(F.col("utilisation_pct") >= 100, "OVER_BUDGET")
         .when(F.col("utilisation_pct") >= 85, "WATCH")
         .otherwise("ON_TRACK")
    )
)
display(comparison.orderBy(F.desc("utilisation_pct")))

# COMMAND ----------
# MAGIC %md
# MAGIC ## 3. Budget alert design
# MAGIC
# MAGIC A practical alert policy can use graduated thresholds:
# MAGIC - 70%: owner visibility and forecast review;
# MAGIC - 85%: warning and optimisation review;
# MAGIC - 100%: budget breach notification and approval for discretionary growth;
# MAGIC - sustained abnormal growth: investigate even before the monthly limit.
# MAGIC
# MAGIC Thresholds are illustrative. Set them based on seasonality, business criticality,
# MAGIC forecast accuracy and the organisation's financial controls.

# COMMAND ----------
# MAGIC %md
# MAGIC ## 4. Forecasting approach
# MAGIC
# MAGIC A simple run-rate projection is a starting point, not a complete forecast.
# MAGIC It performs poorly when usage is seasonal, back-loaded, project-driven or
# MAGIC affected by one-off backfills. Compare:
# MAGIC - month-to-date run rate;
# MAGIC - trailing 7/30/90-day trends;
# MAGIC - known project launches and migrations;
# MAGIC - planned capacity/commitment changes;
# MAGIC - seasonality and peak business periods;
# MAGIC - uncertainty range and forecast confidence.

# COMMAND ----------
forecast_inputs = spark.createDataFrame([
    ("CC-RETAIL", 8450.0, 20, 30),
    ("CC-SUPPLY", 9700.0, 20, 30),
    ("CC-AI", 11200.0, 20, 30),
], ["cost_center", "actual_to_date", "elapsed_days", "month_days"])

run_rate = (
    forecast_inputs
    .withColumn(
        "projected_month_end",
        F.col("actual_to_date") / F.col("elapsed_days") * F.col("month_days")
    )
)
display(run_rate)

# COMMAND ----------
# MAGIC %md
# MAGIC ## 5. Databricks budgets and alerts
# MAGIC
# MAGIC Use the available Databricks budget capabilities and usage policies where
# MAGIC supported by your account. Complement them with system-table queries,
# MAGIC AI/BI dashboards and SQL alerts. Budget notifications are not necessarily
# MAGIC hard spend caps; establish separate preventative controls for resource creation.

# COMMAND ----------
# MAGIC %md
# MAGIC ## 6. Guardrails by compute type
# MAGIC
# MAGIC | Area | Guardrail examples |
# MAGIC |---|---|
# MAGIC | Classic compute | Cluster policies, allowed instance types, worker ceilings, auto-termination |
# MAGIC | Jobs | Job compute, concurrency limits, retries, timeouts, schedules |
# MAGIC | SQL warehouses | Warehouse sizing, autoscaling bounds, auto-stop, permissions |
# MAGIC | Serverless | Usage policies, tags, budgets, workload access and monitoring |
# MAGIC | Model serving | Endpoint ownership, scale bounds, traffic monitoring, model lifecycle |
# MAGIC | AI applications | Token/request budgets, model routing, caching, bounded tool loops |
# MAGIC | Storage | Retention, lifecycle, file compaction and safe cleanup policies |
# MAGIC
# MAGIC Controls must respect reliability, security, data retention and recovery requirements.

# COMMAND ----------
# MAGIC %md
# MAGIC ## 7. FinOps operating cadence
# MAGIC
# MAGIC **Daily:** unusual usage, failed jobs, runaway resources and critical budget alerts.
# MAGIC
# MAGIC **Weekly:** top workload changes, unallocated usage, performance/cost regressions
# MAGIC and optimisation experiments.
# MAGIC
# MAGIC **Monthly:** finance reconciliation, cost-centre showback, forecast variance,
# MAGIC unit economics and commitment utilisation.
# MAGIC
# MAGIC **Quarterly:** workload architecture, capacity strategy, policies, product
# MAGIC adoption, commercial terms and savings realisation.

# COMMAND ----------
# MAGIC %md
# MAGIC ## 8. Roles and accountability
# MAGIC
# MAGIC | Role | Accountability |
# MAGIC |---|---|
# MAGIC | FinOps lead | Framework, reporting, prioritisation and savings validation |
# MAGIC | Platform engineering | Compute policies, tagging, platform telemetry and guardrails |
# MAGIC | Workload owner | Performance, reliability and workload-level optimisation |
# MAGIC | Finance | Budgets, allocation rules, invoice reconciliation and forecasts |
# MAGIC | Business owner | Demand, service levels and value realisation |
# MAGIC | Security/governance | Access controls, retention and audit requirements |

# COMMAND ----------
# MAGIC %md
# MAGIC ## 9. Unit economics scorecard
# MAGIC
# MAGIC Choose metrics that connect platform cost to business value:
# MAGIC - cost per million records ingested;
# MAGIC - cost per successful pipeline run;
# MAGIC - cost per dashboard query or active analyst;
# MAGIC - cost per forecast generated;
# MAGIC - cost per 1,000 model inferences;
# MAGIC - cost per accepted RAG answer or completed agent task.
# MAGIC
# MAGIC Always pair cost with quality, reliability, latency and adoption. Reducing cost
# MAGIC while increasing data defects or failed business outcomes is not optimisation.

# COMMAND ----------
# MAGIC %md
# MAGIC ## 10. Optimisation backlog
# MAGIC
# MAGIC Prioritise each opportunity by expected savings, confidence, engineering effort,
# MAGIC service risk and time to realise. Record a baseline, owner, experiment, outcome
# MAGIC and finance-approved savings. Avoid claiming savings from list-price estimates
# MAGIC until actual contract and invoice impacts are reconciled.
