# Databricks notebook source
# MAGIC %md
# MAGIC # Chapter 25.1 — Model Packaging, MLflow and Unity Catalog
# MAGIC
# MAGIC Prepare a reproducible GlobalMart demand model for online inference.

# COMMAND ----------
# MAGIC %md
# MAGIC ## 1. Model serving lifecycle
# MAGIC
# MAGIC A production model endpoint is the last stage of a governed lifecycle: train, evaluate, package, register, approve, deploy, invoke, monitor and retire. The endpoint should serve a versioned artifact with an explicit input/output contract.

# COMMAND ----------
# MAGIC %md
# MAGIC ## 2. Create synthetic GlobalMart demand data

# COMMAND ----------
from pyspark.sql import functions as F
import pandas as pd
import numpy as np

raw = [
    ("P-101", 18, 2.0, 5, 22.0),
    ("P-102", 4, 3.0, 7, 28.0),
    ("P-103", 25, 1.5, 4, 17.0),
    ("P-104", 11, 2.4, 6, 24.0),
    ("P-105", 31, 1.2, 3, 15.0),
    ("P-106", 8, 2.8, 8, 26.0),
]
schema = "sku string, on_hand double, avg_daily_sales double, lead_time_days double, price double"
demand_sdf = spark.createDataFrame(raw, schema)
display(demand_sdf)

# COMMAND ----------
# MAGIC %md
# MAGIC ## 3. Feature engineering
# MAGIC
# MAGIC The toy target is a synthetic demand estimate for teaching. In a real project, define a time-aware training set, prevent leakage, validate seasonality and promotions, and use a suitable forecasting method.

# COMMAND ----------
features = demand_sdf.withColumn(
    "estimated_next_week_demand",
    F.round(F.col("avg_daily_sales") * 7 + F.col("lead_time_days") * 0.25, 2)
)
display(features)

# COMMAND ----------
# MAGIC %md
# MAGIC ## 4. Train a small model
# MAGIC
# MAGIC Use a simple scikit-learn regressor for the serving lifecycle example. Pin dependencies and retain the training data/version metadata in a production workflow.

# COMMAND ----------
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error
import mlflow
import mlflow.sklearn
from mlflow.models.signature import infer_signature

pdf = features.select(
    "on_hand", "avg_daily_sales", "lead_time_days", "price",
    "estimated_next_week_demand"
).toPandas()

X = pdf[["on_hand", "avg_daily_sales", "lead_time_days", "price"]]
y = pdf["estimated_next_week_demand"]
model = RandomForestRegressor(n_estimators=50, random_state=42, max_depth=4)
model.fit(X, y)
pred = model.predict(X)
mae = mean_absolute_error(y, pred)
print({"training_rows": len(pdf), "training_mae": float(mae)})

# COMMAND ----------
# MAGIC %md
# MAGIC ## 5. Log model with signature and input example
# MAGIC
# MAGIC Unity Catalog models require a model signature. A signature makes the serving contract explicit and helps detect incompatible inputs before deployment. Adjust MLflow arguments for the installed version.

# COMMAND ----------
input_example = X.head(2)
signature = infer_signature(X, model.predict(X))

with mlflow.start_run() as run:
    mlflow.sklearn.log_model(
        sk_model=model,
        artifact_path="globalmart_demand_model",
        signature=signature,
        input_example=input_example,
    )
    print("run_id:", run.info.run_id)

# COMMAND ----------
# MAGIC %md
# MAGIC ## 6. Register to Unity Catalog
# MAGIC
# MAGIC Replace the catalog and schema with governed locations. The model name below is an example. Ensure the registering identity has the required catalog/schema privileges and model creation rights.

# COMMAND ----------
# MAGIC %python
# MAGIC # Example registration pattern. Use the run_id printed above and verify
# MAGIC # the MLflow version and Unity Catalog registry configuration.
# MAGIC #
# MAGIC # model_uri = f"runs:/{run_id}/globalmart_demand_model"
# MAGIC # registered = mlflow.register_model(
# MAGIC #     model_uri=model_uri,
# MAGIC #     name="main.ml_models.globalmart_demand"
# MAGIC # )
# MAGIC # Record the registered version and attach owner, purpose, training
# MAGIC # dataset, evaluation results and approval metadata.

# COMMAND ----------
# MAGIC %md
# MAGIC ## 7. Pre-deployment checklist
# MAGIC - Model signature and input example are present.
# MAGIC - Dependencies are pinned and available to serving.
# MAGIC - Model artifact and source lineage are recorded.
# MAGIC - Offline evaluation meets acceptance thresholds.
# MAGIC - PII and sensitive features are reviewed.
# MAGIC - Unity Catalog ownership and grants are correct.
# MAGIC - Model version is approved for the intended environment.
# MAGIC
# MAGIC ## Key takeaways
# MAGIC A serving endpoint is only as reliable as the model artifact and its contract. Reproducible packaging, signatures, dependency management, evaluation and governed registration should precede deployment.
