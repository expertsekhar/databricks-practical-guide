# Chapter 04 — Spark SQL and Advanced Query Engineering

## Learning objectives
- Create and query temporary and global temporary views.
- Write maintainable SQL using CTEs, subqueries, joins, and conditional expressions.
- Apply grouping sets, ROLLUP, CUBE, and analytical window functions.
- Inspect logical and physical plans with EXPLAIN.
- Understand Catalyst optimisation and Adaptive Query Execution (AQE).
- Diagnose common SQL performance issues using plans and runtime evidence.

## Prerequisites
Complete Chapters 01–03 or have equivalent Spark DataFrame and SQL experience. Run on a Databricks workspace with Spark compute.

## Notebooks
1. `01_spark_sql_fundamentals.py` — views, CTEs, joins, subqueries, and reusable SQL patterns.
2. `02_advanced_analytics_and_optimisation.py` — grouping analytics, windows, EXPLAIN, and AQE inspection.

All datasets are generated in the notebook. No external files or catalog privileges are required.

## Notes
- Temporary views are scoped to the SparkSession; global temporary views are scoped to the Spark application and are referenced through `global_temp`.
- SQL syntax and available features can vary with Databricks Runtime and Spark version.
- AQE is runtime-dependent. Inspect effective settings and the final executed plan rather than assuming a particular optimisation occurred.
- Use representative workloads and Spark UI evidence for performance conclusions; do not treat small synthetic examples as benchmarks.
