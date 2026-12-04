# Chapter 02 — Apache Spark Architecture and Fundamentals

## Learning objectives
By the end of this chapter, you should be able to:
- Explain the roles of the Spark driver, executors, and cluster manager.
- Describe how a Spark application is divided into jobs, stages, and tasks.
- Distinguish transformations from actions and explain lazy evaluation.
- Compare narrow and wide transformations.
- Inspect partitions and execution plans.
- Recognise common causes of unnecessary shuffles and skew.

## Prerequisites
- Complete Chapter 01 or understand how to create a Spark DataFrame.
- Access to a Databricks workspace with Spark compute.
- Basic Python and SQL familiarity.

## Notebooks
1. `01_spark_execution_model.py` — SparkSession, transformations, actions, query plans, jobs and stages.
2. `02_partitions_and_shuffles.py` — partitions, narrow/wide transformations, repartitioning, coalescing, and skew demonstrations.

Run each notebook from top to bottom. Spark UI details and physical plans can vary by Databricks Runtime, data size, and execution settings.

## Expected outcomes
You will be able to explain the execution path of a DataFrame operation, inspect a physical plan, observe partition counts, and identify where a shuffle may occur.

## Cost and safety
Use the smallest practical compute and modest generated data. These experiments are for learning, not benchmark comparisons. Stop compute after use.
