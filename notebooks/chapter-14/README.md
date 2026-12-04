# Chapter 14 — Databricks Machine Learning and MLflow

This chapter introduces an end-to-end machine-learning lifecycle on Databricks using the GlobalMart retail case study. It covers experiment design, feature preparation, reproducible training, evaluation, model tracking, governed model registration and deployment patterns.

## Learning outcomes
- Explain the machine-learning lifecycle on Databricks.
- Prepare training and evaluation datasets using Spark.
- Track parameters, metrics, artifacts and models with MLflow.
- Train and compare reproducible scikit-learn models.
- Evaluate classification models using appropriate metrics.
- Register models in the Unity Catalog model registry.
- Understand model aliases, version governance and deployment options.
- Plan batch inference and online model serving.

## Repository contents
| File | Purpose |
|---|---|
| `01_ml_lifecycle_and_experiment_tracking.py` | MLflow experiments, data preparation and baseline training |
| `02_model_evaluation_and_registry.py` | Evaluation, model comparison and Unity Catalog registration |
| `03_batch_inference_and_serving.py` | Batch scoring, deployment patterns and monitoring |
| `../../exercises/chapter-14-mlflow-machine-learning.md` | Practical exercises |
| `../../architecture/diagrams/chapter-14-ml-lifecycle.mmd` | ML lifecycle architecture |
| `../../architecture/diagrams/chapter-14-model-promotion.mmd` | Model promotion workflow |

## GlobalMart use case
Predict whether a customer is likely to place another order in the next 30 days. The illustrative feature set includes order frequency, recency, lifetime spend and average basket value. The label must be created from a time-bounded observation and outcome window to prevent target leakage.

## Prerequisites
- Chapters 1–13 and familiarity with Spark DataFrames and Delta Lake.
- A Databricks workspace with MLflow tracking enabled.
- Unity Catalog privileges to create and manage registered models for the registry exercise.
- A governed feature/training data source and an approved compute environment.

## Technical notes
- The notebooks use MLflow's tracking and model APIs and scikit-learn. Installed library versions and Databricks Runtime compatibility should be verified in the target workspace.
- Unity Catalog model names use the three-level form `<catalog>.<schema>.<model_name>`. Registry permissions and model signatures are required for governed promotion workflows.
- Model aliases are mutable references to model versions; use them for deployment stages such as `Champion`, not as immutable audit identifiers.
- The examples are instructional. Replace placeholder catalog/schema names and feature-table references with governed resources.
- These assets have been committed as source material and have not been executed against a live Databricks workspace in this commit.
