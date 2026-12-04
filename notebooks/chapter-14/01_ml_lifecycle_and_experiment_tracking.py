# Databricks notebook source
# MAGIC %md
# MAGIC # Chapter 14.1 — ML Lifecycle and MLflow Experiment Tracking
# MAGIC
# MAGIC This notebook builds a reproducible baseline for the GlobalMart repeat-purchase classification use case. The target is illustrative: define it using a historical observation window and a subsequent 30-day outcome window. Never use future information in training features.
# COMMAND ----------
import mlflow
import mlflow.sklearn
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score, roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
# COMMAND ----------
# MAGIC %md
# MAGIC ## 1. Create a reproducible training dataset
# MAGIC
# MAGIC Replace this illustrative synthetic dataset with a point-in-time-correct feature snapshot from a governed Delta table. Features must be calculated using information available at the prediction timestamp.
# COMMAND ----------
rng = np.random.default_rng(42)
n = 5000
features = pd.DataFrame({
    "orders_last_90d": rng.poisson(3.0, n),
    "days_since_last_order": rng.integers(1, 120, n),
    "lifetime_spend": rng.gamma(3.0, 120.0, n),
    "avg_basket_value": rng.gamma(2.5, 35.0, n),
})
logit = (
    1.2
    + 0.35 * features["orders_last_90d"]
    - 0.025 * features["days_since_last_order"]
    + 0.0015 * features["lifetime_spend"]
)
probability = 1.0 / (1.0 + np.exp(-logit))
features["will_reorder_30d"] = (rng.random(n) < probability).astype(int)
# COMMAND ----------
# MAGIC %md
# MAGIC ## 2. Split data and build a pipeline
# MAGIC
# MAGIC For real retail data, prefer a time-based split that reflects deployment conditions. Random splitting is used here only to keep the introductory exercise self-contained.
# COMMAND ----------
feature_columns = ["orders_last_90d", "days_since_last_order", "lifetime_spend", "avg_basket_value"]
X = features[feature_columns]
y = features["will_reorder_30d"]
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)
preprocessor = ColumnTransformer([
    ("numeric", Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler()),
    ]), feature_columns)
])
model = Pipeline([
    ("preprocessor", preprocessor),
    ("classifier", LogisticRegression(max_iter=1000, class_weight="balanced")),
])
# COMMAND ----------
# MAGIC %md
# MAGIC ## 3. Track an experiment with MLflow
# MAGIC
# MAGIC In Databricks, MLflow tracking is commonly integrated with the workspace. Set an explicit experiment path when you want team-level organisation and access control.
# COMMAND ----------
# Optional: set a workspace experiment path appropriate to your team.
# mlflow.set_experiment("/Shared/GlobalMart/RepeatPurchase")

with mlflow.start_run(run_name="globalmart-logistic-baseline"):
    mlflow.log_param("model_type", "LogisticRegression")
    mlflow.log_param("max_iter", 1000)
    mlflow.log_param("class_weight", "balanced")
    mlflow.log_param("random_state", 42)

    model.fit(X_train, y_train)
    predictions = model.predict(X_test)
    probabilities = model.predict_proba(X_test)[:, 1]

    metrics = {
        "accuracy": accuracy_score(y_test, predictions),
        "precision": precision_score(y_test, predictions, zero_division=0),
        "recall": recall_score(y_test, predictions, zero_division=0),
        "f1": f1_score(y_test, predictions, zero_division=0),
        "roc_auc": roc_auc_score(y_test, probabilities),
    }
    mlflow.log_metrics(metrics)
    mlflow.sklearn.log_model(
        sk_model=model,
        name="repeat_purchase_model",
        input_example=X_train.head(5),
    )
    print(metrics)
# COMMAND ----------
# MAGIC %md
# MAGIC ## 4. Inspect runs
# MAGIC
# MAGIC Use the MLflow Experiments UI to compare runs, parameters, metrics and model artifacts. For repeatable team workflows, log the source revision, dataset version, feature definitions and training configuration alongside model metrics.
# COMMAND ----------
# Example: search runs in the active experiment after configuring its path.
# experiment = mlflow.get_experiment_by_name("/Shared/GlobalMart/RepeatPurchase")
# if experiment:
#     runs = mlflow.search_runs(experiment_ids=[experiment.experiment_id])
#     display(runs)
# COMMAND ----------
# MAGIC %md
# MAGIC ## 5. Production data requirements
# MAGIC
# MAGIC - Build labels from an explicit observation and future outcome window.
# MAGIC - Exclude post-outcome information and identifiers that leak the target.
# MAGIC - Use time-based validation for temporal retail behaviour.
# MAGIC - Record data/table versions and feature definitions.
# MAGIC - Monitor class balance, missingness and drift between training and serving.
