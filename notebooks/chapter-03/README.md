# Chapter 03 — PySpark Programming in Depth

## Learning objectives
By completing this chapter, you will be able to:
- Build DataFrames with explicit schemas and inspect their structure.
- Apply built-in PySpark functions for filtering, projection, conditional logic, and null handling.
- Join datasets and aggregate business metrics.
- Use window functions for ranking and running calculations.
- Explain why native Spark expressions are usually preferable to Python UDFs.
- Inspect query plans and apply practical performance habits.

## Prerequisites
- Chapters 01 and 02, or equivalent familiarity with Spark DataFrames and execution plans.
- A Databricks workspace with Spark compute.
- Basic Python and SQL.

## Notebooks
1. `01_dataframe_schema_and_transformations.py` — schemas, DataFrame operations, built-in functions, null handling.
2. `02_joins_aggregations_and_windows.py` — joins, aggregations, and analytical window functions.
3. `03_udfs_and_performance_patterns.py` — UDF trade-offs, explain plans, and practical coding patterns.

Run the notebooks from top to bottom. Examples use generated GlobalMart-style data and do not require external files.

## Expected outcomes
You will build a small customer and sales analytics pipeline using idiomatic PySpark and explain the choices that affect correctness and execution efficiency.

## Practical guidance
Prefer built-in Spark SQL functions over Python UDFs when an equivalent expression exists. Validate join cardinality and null behaviour rather than assuming source data is clean. Performance observations vary with data size, runtime, and compute configuration.
