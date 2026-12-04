# Chapter 02 — Spark Architecture and Fundamentals Exercises

Complete these exercises after running both Chapter 02 notebooks.

## Exercise 1 — Architecture
1. Describe the responsibilities of the driver and executors.
2. Explain the roles of jobs, stages, and tasks.
3. Explain why the number of executors is not the same as the number of tasks.
4. Identify where you can inspect jobs and stages in the Spark UI.

## Exercise 2 — Lazy evaluation
1. Create a DataFrame transformation chain using filter, select, and withColumn.
2. Explain which statements define transformations and which statements trigger execution.
3. Inspect the physical plan before and after an action.
4. Explain why an action can cause the entire upstream lineage to be evaluated.

## Exercise 3 — Narrow and wide transformations
1. Create a filter/select pipeline and inspect its plan.
2. Create a groupBy aggregation and inspect its plan.
3. Identify exchange or shuffle operators where present.
4. Explain why a groupBy typically requires data movement.

## Exercise 4 — Partitions
1. Record the initial partition count of a generated DataFrame.
2. Repartition it by region and compare the plan.
3. Coalesce it to fewer partitions.
4. Explain the trade-offs between repartition and coalesce.

## Exercise 5 — Data skew
1. Generate a dataset where one key represents most records.
2. Calculate the key frequency distribution.
3. Explain how skew can affect task duration and resource utilisation.
4. Propose two mitigation strategies and explain their trade-offs.

## Extension challenge
Design a small experiment comparing aggregation by a balanced key and a skewed key. Record partition counts, physical plans, and Spark UI observations. Avoid claiming performance improvements from a single small run; explain the limitations of the experiment.
