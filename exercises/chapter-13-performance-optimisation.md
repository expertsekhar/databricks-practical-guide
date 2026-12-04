# Chapter 13 Exercises — Performance Tuning and Optimisation

Use a representative GlobalMart orders fact table and store/product dimensions. Perform experiments in a development environment and retain the query plans and runtime evidence.

## Exercise 1 — Establish a baseline

1. Select a date-filtered sales aggregation joining orders to store and product dimensions.
2. Capture the formatted physical plan.
3. Run several trials under a documented cache and concurrency condition.
4. Record runtime, bytes scanned, files read, shuffle read/write, spill and task-duration distribution.
5. Identify the dominant bottleneck.

**Deliverable:** baseline benchmark and evidence-based diagnosis.

## Exercise 2 — Reduce scan volume

1. Compare a query that selects all columns with one that projects only required columns.
2. Compare predicate placement and selectivity.
3. Inspect scan filters and data skipping in the query profile.
4. Confirm identical results.

**Deliverable:** plan comparison and explanation of scan reduction.

## Exercise 3 — Investigate partitioning

1. Inspect table size, file count and existing partition columns.
2. Create a development copy partitioned by a suitable low-cardinality date key.
3. Compare date-filtered and non-date-filtered workloads.
4. Quantify partition/file counts and maintenance cost.
5. Explain why high-cardinality keys are poor partition candidates.

**Deliverable:** partitioning recommendation backed by measurements.

## Exercise 4 — OPTIMIZE and file sizing

1. Measure file count and size distribution before compaction.
2. Run OPTIMIZE on a test table.
3. Repeat representative reads.
4. Compare read improvement with rewrite time and compute cost.

**Deliverable:** compaction benchmark and maintenance schedule proposal.

## Exercise 5 — Compare Z-ORDER and liquid clustering

1. Identify frequent selective filters in GlobalMart queries.
2. Create separate test tables using supported Z-ORDER and liquid clustering strategies.
3. Run the same query suite against each layout.
4. Compare bytes scanned, files read, runtime and maintenance cost.
5. Document feature/runtime prerequisites and why the strategies should not be combined blindly.

**Deliverable:** data-layout decision record.

## Exercise 6 — Join strategy and skew

1. Inspect dimension sizes and join cardinalities.
2. Compare the default join plan with a broadcast-hinted plan where appropriate.
3. Profile a deliberately skewed key distribution.
4. Evaluate AQE skew handling before attempting salting.
5. Verify result correctness and memory impact.

**Deliverable:** join optimisation report.

## Exercise 7 — Photon and AQE evaluation

Where the workspace permits, compare eligible Photon-enabled and non-Photon compute for the same workload. Inspect AQE configuration and final plans. Record runtime, throughput and total compute cost; do not compare dissimilar cluster sizes or cache states.

**Deliverable:** Photon/AQE benchmark.

## Exercise 8 — Production performance review

Prepare a short review covering workload SLOs, concurrency, compute sizing, query patterns, table layout, maintenance windows, monitoring thresholds, cost controls and rollback strategy.

**Deliverable:** production optimisation plan.

## Review questions

1. What evidence can the physical plan provide before a query runs?
2. Why should runtime query profiles be examined after execution?
3. What is the difference between partition pruning and data skipping?
4. When can OPTIMIZE improve performance, and what does it cost?
5. How does Z-ORDER differ from liquid clustering?
6. Why can a broadcast join improve performance and also create memory pressure?
7. What problems can AQE address?
8. Why should Photon be benchmarked against the workload rather than assumed to improve every query?
9. Why can excessive repartitioning make a query slower?
10. Which metrics should be included in a performance-versus-cost decision?

## Suggested solution principles

- Establish a repeatable baseline and change one major variable at a time.
- Use plans and runtime metrics together.
- Optimise data layout for actual filter and join patterns.
- Select partitioning and clustering based on table size, cardinality and workload evidence.
- Use hints and salting only when diagnostics justify them.
- Evaluate latency, throughput, reliability and cost together.
