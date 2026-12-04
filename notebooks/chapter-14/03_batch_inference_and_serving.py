# Databricks notebook source
# MAGIC %md
# MAGIC # Chapter 14.3 — Batch Inference and Model Serving
# MAGIC
# MAGIC This notebook illustrates batch scoring with a registered Unity Catalog model and outlines an online serving pattern. Model serving availability, endpoint configuration and permissions depend on the workspace and cloud region.
# COMMAND ----------
import mlflow
import pandas as pd
from pyspark.sql import functions as F
# COMMAND ----------
# MAGIC %md
# MAGIC ## 1. Load the governed feature snapshot
# MAGIC
# MAGIC Replace the table and model names with approved resources. The inference feature contract must match the model signature and training-time transformations.
# COMMAND ----------
features_sdf = spark.table("<catalog>.<schema>.gm_customer_features")
feature_columns = ["orders_last_90d", "days_since_last_order", "lifetime_spend", "avg_basket_value"]
scoring_input = features_sdf.select("customer_id", *feature_columns)
# COMMAND ----------
# MAGIC %md
# MAGIC ## 2. Load a model version through a Unity Catalog alias
# MAGIC
# MAGIC An alias is a mutable pointer to a version. Resolve it at scoring time, and record the concrete model version used for each scoring run so predictions remain auditable.
# COMMAND ----------
MODEL_URI = "models:/<catalog>.<schema>.globalmart_repeat_purchase@Champion"
# Example when the model has been registered and the alias assigned:
# pyfunc_model = mlflow.pyfunc.load_model(MODEL_URI)
# COMMAND ----------
# MAGIC %md
# MAGIC ## 3. Batch inference pattern
# MAGIC
# MAGIC For moderate scoring volumes, a Pandas batch can demonstrate the model contract. For large datasets, use a distributed inference pattern supported by the chosen runtime and MLflow model flavour rather than collecting all customer rows to the driver.
# COMMAND ----------
# Example for a small sample only; do not collect a production-scale feature table.
# sample_pdf = scoring_input.limit(1000).toPandas()
# model_input = sample_pdf[feature_columns]
# probabilities = pyfunc_model.predict(model_input)
# scored_pdf = sample_pdf[["customer_id"]].copy()
# scored_pdf["reorder_probability"] = probabilities
# scored_sdf = spark.createDataFrame(scored_pdf)
# COMMAND ----------
# MAGIC %md
# MAGIC ## 4. Persist predictions with lineage metadata
# MAGIC
# MAGIC Persist predictions to a governed Delta table with scoring timestamp, source feature snapshot/version and concrete model version. Use an idempotent key or MERGE strategy so retries do not create duplicate customer/date predictions.
# MAGIC
# MAGIC ```sql
# MAGIC CREATE TABLE IF NOT EXISTS <catalog>.<schema>.gm_repeat_purchase_scores (
# MAGIC   customer_id STRING,
# MAGIC   scoring_date DATE,
# MAGIC   reorder_probability DOUBLE,
# MAGIC   model_version STRING,
# MAGIC   scored_at TIMESTAMP
# MAGIC ) USING DELTA;
# MAGIC ```
# COMMAND ----------
# MAGIC %md
# MAGIC ## 5. Online model serving pattern
# MAGIC
# MAGIC For low-latency application scoring, deploy an approved model version to a supported Databricks Model Serving endpoint. An application authenticates using an approved identity, validates the request against the model signature and calls the endpoint. Keep secrets out of notebooks and source control.
# MAGIC
# MAGIC **Deployment checklist:** endpoint access control, input schema validation, request/response logging policy, latency and throughput SLOs, autoscaling/cost limits, rollback to a prior model version, and monitoring for drift and prediction quality.
# COMMAND ----------
# MAGIC %md
# MAGIC ## 6. Monitoring and feedback loop
# MAGIC
# MAGIC - Monitor request volume, latency, errors and endpoint capacity for online serving.
# MAGIC - Monitor batch completion, row counts, nulls and score distributions for batch inference.
# MAGIC - Compare feature distributions with training baselines.
# MAGIC - Join predictions to later outcomes to measure real-world performance.
# MAGIC - Trigger review and retraining only when evidence and governance policy support it.
