# Chapter 13 — Databricks Performance Tuning and Optimisation

This chapter develops a systematic approach to improving Spark and Delta Lake workloads on Databricks. GlobalMart provides a recurring workload for diagnosing slow queries, reducing shuffle and scan costs, improving data layout and measuring the effect of changes.

## Learning outcomes
- Read Spark physical and logical execution plans.
- Use query profiles and Spark UI evidence to locate bottlenecks.
- Reduce unnecessary scans, shuffles and wide transformations.
- Choose partitioning and file-layout strategies based on access patterns.
- Apply Delta Lake OPTIMIZE, Z-ORDER and liquid clustering appropriately.
- Understand Photon and Adaptive Query Execution (AQE).
- Diagnose skewed joins and small-file problems.
- Benchmark performance and cost using repeatable methods.

## Repository contents
| File | Purpose |
|---|---|
| `01_query_plans_and_spark_profiling.py` | Explain plans, query profiles and measurement workflow |
| `02_data_layout_delta_optimisation.py` | Partitioning, file sizing, OPTIMIZE, Z-ORDER and liquid clustering |
| `03_joins_skew_photon_and_aqe.py` | Join strategies, skew, AQE and Photon considerations |
| `../../exercises/chapter-13-performance-optimisation.md` | Hands-on exercises |
| `../../architecture/diagrams/chapter-13-performance-diagnostics.mmd` | Performance diagnostic workflow |
| `../../architecture/diagrams/chapter-13-query-execution.mmd` | Query execution and optimisation flow |

## GlobalMart workload
Use a large orders fact table and supporting dimensions. The representative analytical workload filters a date range, joins store and product dimensions, and aggregates sales. Use a consistent dataset, cluster policy, runtime, concurrency level and cache state when comparing alternatives.

## Performance engineering principles
1. Establish a baseline before changing code or compute.
2. Identify whether the bottleneck is CPU, memory, I/O, shuffle, skew, concurrency or planning.
3. Change one major variable at a time.
4. Compare query plans and runtime metrics, not just wall-clock time.
5. Measure cost alongside latency and throughput.
6. Re-test with representative data volume and concurrency.

## Important notes
- Partitioning is not a universal optimisation. Avoid high-cardinality partition columns and excessive directory/file counts.
- Z-ORDER and liquid clustering are alternative data-layout approaches; do not apply both blindly to the same table. Availability and recommended syntax depend on table features and Databricks Runtime.
- Photon and AQE capabilities depend on compute/runtime configuration. Confirm the active environment and inspect actual plans.
- `OPTIMIZE`, `ZORDER BY`, `CLUSTER BY` and predictive optimisation support vary by table type, runtime and workspace configuration.
- Notebooks use illustrative table names and are learning assets. They have not been run against a live Databricks workspace in this commit.
