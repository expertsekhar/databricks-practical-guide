# Databricks notebook source
# MAGIC %md
# MAGIC # Chapter 27.2 — Compute Right-Sizing and Workload Economics
# MAGIC
# MAGIC FinOps is not simply choosing the smallest cluster. It is choosing a
# MAGIC configuration that meets business service levels at an efficient total cost.
# MAGIC This notebook builds a workload classification and benchmarking method.

# COMMAND ----------
# MAGIC %md
# MAGIC ## 1. Classify workloads before sizing
# MAGIC
# MAGIC | Workload | Typical profile | Design considerations |
# MAGIC |---|---|---|
# MAGIC | Batch ETL | Scheduled, throughput-oriented | Job compute, autoscaling, efficient file layout |
# MAGIC | Streaming | Continuous or bursty | Stable latency, state size, backpressure, recovery |
# MAGIC | Interactive engineering | Human-driven, variable idle time | Auto-termination, shared policies, right-sized compute |
# MAGIC | BI and SQL | Concurrency and query-latency sensitive | Warehouse size, autoscaling, query patterns |
# MAGIC | ML training | Data/compute intensive | CPU/GPU fit, experiment duration, checkpointing |
# MAGIC | Model serving | Latency and availability sensitive | Request rate, scale behaviour, model size |
# MAGIC
# MAGIC Use serverless where supported and appropriate, but benchmark real workloads.
# MAGIC Availability, pricing and feature support vary by cloud, region and workspace.

# COMMAND ----------
# MAGIC %md
# MAGIC ## 2. Define a benchmark contract
# MAGIC
# MAGIC Every benchmark should record:
# MAGIC - source commit and workload version;
# MAGIC - data volume, shape and representative skew;
# MAGIC - compute type, runtime, worker/warehouse size and configuration;
# MAGIC - wall-clock duration, throughput, concurrency and failure rate;
# MAGIC - DBU usage and cloud infrastructure cost where separately applicable;
# MAGIC - output correctness and service-level objective.
# MAGIC
# MAGIC Compare cost per successful output, not only elapsed time.

# COMMAND ----------
from pyspark.sql import functions as F
from pyspark.sql import types as T
from decimal import Decimal

benchmark_schema = T.StructType([
    T.StructField("run_id", T.StringType(), False),
    T.StructField("workload", T.StringType(), False),
    T.StructField("compute_mode", T.StringType(), False),
    T.StructField("duration_minutes", T.DoubleType(), False),
    T.StructField("usage_dbu", T.DoubleType(), False),
    T.StructField("cloud_cost_estimate", T.DecimalType(12, 2), True),
    T.StructField("records_processed", T.LongType(), False),
    T.StructField("successful", T.BooleanType(), False),
])
benchmark_rows = [
    ("r1", "daily_orders", "classic_job", 18.0, 12.5, Decimal("4.20"), 2_000_000, True),
    ("r2", "daily_orders", "serverless_job", 12.0, 10.8, Decimal("3.60"), 2_000_000, True),
    ("r3", "daily_orders", "large_classic_job", 8.0, 17.2, Decimal("5.80"), 2_000_000, True),
    ("r4", "daily_orders", "classic_job", 15.0, 11.0, Decimal("3.80"), 2_000_000, False),
]
benchmarks = spark.createDataFrame(benchmark_rows, benchmark_schema)
display(benchmarks)

# COMMAND ----------
# MAGIC %md
# MAGIC ## 3. Calculate comparable unit economics
# MAGIC
# MAGIC This synthetic dataset illustrates a method only. The cloud-cost estimate
# MAGIC is supplied as an input; it is not derived from DBUs or Databricks list price.

# COMMAND ----------
unit_economics = (
    benchmarks
    .filter(F.col("successful"))
    .withColumn("dbu_per_million_records",
                F.col("usage_dbu") / (F.col("records_processed") / F.lit(1_000_000)))
    .withColumn("estimated_total_cost",
                F.col("cloud_cost_estimate"))
    .withColumn("cost_per_million_records",
                F.col("estimated_total_cost") /
                (F.col("records_processed") / F.lit(1_000_000)))
)
display(unit_economics.orderBy("cost_per_million_records"))

# COMMAND ----------
# MAGIC %md
# MAGIC ## 4. Compare speed and cost together
# MAGIC
# MAGIC A configuration is attractive only if it meets the workload's quality and
# MAGIC latency requirements. A failed run is not a valid low-cost alternative.

# COMMAND ----------
summary = (
    unit_economics
    .groupBy("workload", "compute_mode")
    .agg(
        F.avg("duration_minutes").alias("avg_duration_min"),
        F.avg("usage_dbu").alias("avg_dbu"),
        F.avg("cost_per_million_records").alias("cost_per_million_records"),
        F.count("*").alias("successful_runs"),
    )
)
display(summary.orderBy("cost_per_million_records"))

# COMMAND ----------
# MAGIC %md
# MAGIC ## 5. Classic compute optimisation
# MAGIC
# MAGIC Review:
# MAGIC - workload-specific job compute rather than persistent interactive compute;
# MAGIC - cluster policies that restrict oversized or expensive configurations;
# MAGIC - autoscaling and sensible worker limits for variable workloads;
# MAGIC - auto-termination for interactive resources;
# MAGIC - instance pools only where startup latency and economics justify them;
# MAGIC - Photon benchmarking for supported workloads;
# MAGIC - data layout, file sizing, partitioning, caching and shuffle efficiency.
# MAGIC
# MAGIC Avoid tuning cluster size before examining the query plan and Spark UI.
# MAGIC A poor join strategy or skewed partition can waste any size of cluster.

# COMMAND ----------
# MAGIC %md
# MAGIC ## 6. SQL warehouse economics
# MAGIC
# MAGIC Size warehouses for concurrency and query complexity. Analyse query history,
# MAGIC warehouse start/stop and scale events, queueing, query duration and idle time.
# MAGIC Consider serverless warehouses where supported and benchmark their startup,
# MAGIC scaling, performance and billing behaviour with representative queries.
# MAGIC
# MAGIC Avoid leaving oversized warehouses running during low-demand periods. Do not
# MAGIC reduce capacity if doing so breaks dashboard latency or concurrency objectives.

# COMMAND ----------
# MAGIC %md
# MAGIC ## 7. Serverless workload economics
# MAGIC
# MAGIC Serverless can reduce operational overhead and improve elasticity, but its
# MAGIC cost/performance must be measured. Compare standard and performance-optimised
# MAGIC modes where available, using the same workload, data and output checks.
# MAGIC Billing records can appear with delay; allow for that when measuring a run.

# COMMAND ----------
# MAGIC %md
# MAGIC ## 8. ML and GenAI cost drivers
# MAGIC
# MAGIC | Workload | Cost levers |
# MAGIC |---|---|
# MAGIC | Model training | Feature/data reuse, GPU selection, early stopping, experiment pruning |
# MAGIC | Batch inference | Batch size, model choice, partitioning, inference throughput |
# MAGIC | Online serving | Model size, request volume, concurrency, scaling and idle capacity |
# MAGIC | RAG | Chunk count, embedding dimensions, index refresh frequency, retrieval depth |
# MAGIC | Agents | Model routing, token budgets, tool-call limits, caching and bounded loops |
# MAGIC
# MAGIC Track both infrastructure consumption and workload-level metrics such as
# MAGIC tokens, requests, successful answers, latency and evaluation quality.

# COMMAND ----------
# MAGIC %md
# MAGIC ## 9. Capacity planning
# MAGIC
# MAGIC Forecast by workload family rather than applying a single growth factor:
# MAGIC - baseline scheduled demand;
# MAGIC - peak and seasonal demand;
# MAGIC - new projects and expected adoption;
# MAGIC - concurrency and service-level requirements;
# MAGIC - growth in data volume, retention and refresh frequency;
# MAGIC - contingency for retries, backfills and incidents.
# MAGIC
# MAGIC Reserve capacity only where contract terms and utilisation patterns justify it.
# MAGIC Keep a forecast range and record assumptions instead of presenting a single
# MAGIC estimate as certain.

# COMMAND ----------
# MAGIC %md
# MAGIC ## 10. Optimisation decision record
# MAGIC
# MAGIC For each change, record baseline, hypothesis, owner, risk, expected savings,
# MAGIC observed savings, performance impact and rollback criteria. Use a controlled
# MAGIC experiment; do not change several variables at once if attribution matters.
