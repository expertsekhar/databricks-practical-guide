# Databricks notebook source
# MAGIC %md
# MAGIC # Chapter 14.2 — Model Evaluation and Unity Catalog Registry
# MAGIC
# MAGIC This notebook evaluates candidate models and illustrates registering a selected model in Unity Catalog. Registry operations require suitable Unity Catalog privileges and a workspace configured for the Unity Catalog model registry.
# COMMAND ----------
import mlflow
import mlflow.sklearn
import numpy as np
import pandas as pd
from mlflow.models import infer_signature
from sklearn.ensemble import RandomForestClassifier, HistGradientBoostingClassifier
from sklearn.metrics import classification_report, confusion_matrix, roc_auc_score, average_precision_score
from sklearn.model_selection import train_test_split
# COMMAND ----------
# MAGIC %md
# MAGIC ## 1. Prepare the illustrative dataset
# MAGIC
# MAGIC In production, load the point-in-time-correct GlobalMart feature snapshot used by Notebook 1 and preserve its data version. Synthetic data is used here to make the notebook independently understandable.
# COMMAND ----------
rng = np.random.default_rng(7)
n = 4000
X = pd.DataFrame({
    "orders_last_90d": rng.poisson(3.0, n),
    "days_since_last_order": rng.integers(1, 120, n),
    "lifetime_spend": rng.gamma(3.0, 100.0, n),
    "avg_basket_value": rng.gamma(2.5, 30.0, n),
})
score = 0.8 + 0.3 * X.orders_last_90d - 0.02 * X.days_since_last_order + 0.001 * X.lifetime_spend
p = 1 / (1 + np.exp(-score))
y = (rng.random(n) < p).astype(int)
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.25, random_state=7, stratify=y)
# COMMAND ----------
# MAGIC %md
# MAGIC ## 2. Train and compare candidates
# MAGIC
# MAGIC Compare more than one model under the same split. Select a model based on business costs, calibration, stability and operational requirements—not a single metric alone.
# COMMAND ----------
candidates = {
    "random_forest": RandomForestClassifier(n_estimators=150, max_depth=8, random_state=7, class_weight="balanced"),
    "hist_gradient_boosting": HistGradientBoostingClassifier(max_iter=120, learning_rate=0.08, random_state=7),
}
results = []
for name, estimator in candidates.items():
    with mlflow.start_run(run_name=f"globalmart-{name}"):
        estimator.fit(X_train, y_train)
        pred = estimator.predict(X_test)
        proba = estimator.predict_proba(X_test)[:, 1] if hasattr(estimator, "predict_proba") else None
        metrics = {
            "roc_auc": roc_auc_score(y_test, proba) if proba is not None else float("nan"),
            "average_precision": average_precision_score(y_test, proba) if proba is not None else float("nan"),
        }
        mlflow.log_param("candidate", name)
        mlflow.log_metrics(metrics)
        mlflow.sklearn.log_model(estimator, name="model")
        results.append({"candidate": name, **metrics})

results_df = pd.DataFrame(results).sort_values("roc_auc", ascending=False)
display(results_df)
# COMMAND ----------
# MAGIC %md
# MAGIC ## 3. Inspect classification errors
# COMMAND ----------
selected_name = results_df.iloc[0]["candidate"]
selected_model = candidates[selected_name]
predictions = selected_model.predict(X_test)
print(classification_report(y_test, predictions, zero_division=0))
print("Confusion matrix:")
print(confusion_matrix(y_test, predictions))
# COMMAND ----------
# MAGIC %md
# MAGIC ## 4. Register a selected model in Unity Catalog
# MAGIC
# MAGIC Replace the placeholders with an approved catalog and schema. The model must be logged with an MLflow model signature. In a governed workflow, registration should follow evaluation, review and approval rather than automatically promoting the top metric.
# COMMAND ----------
# Example registration flow. Execute after setting the target name and selecting
# a reviewed run from the experiment UI or an explicit run ID.
UC_MODEL_NAME = "<catalog>.<schema>.globalmart_repeat_purchase"

# Example for a selected model in the current run context:
# with mlflow.start_run(run_name="globalmart-reviewed-candidate") as run:
#     selected_model.fit(X_train, y_train)
#     signature = infer_signature(X_train, selected_model.predict(X_train))
#     model_info = mlflow.sklearn.log_model(
#         selected_model,
#         name="model",
#         signature=signature,
#         input_example=X_train.head(5),
#     )
#     registered = mlflow.register_model(model_info.model_uri, UC_MODEL_NAME)
#     print(registered.name, registered.version)
# COMMAND ----------
# MAGIC %md
# MAGIC ## 5. Model version governance
# MAGIC
# MAGIC - Use a three-level Unity Catalog name: catalog, schema and model.
# MAGIC - Grant model privileges to groups and service principals according to role.
# MAGIC - Record training data version, code revision, metrics and approval evidence.
# MAGIC - Use aliases such as `Champion` or `Challenger` as mutable deployment references.
# MAGIC - Retain immutable model version numbers for audit and rollback.
# MAGIC - Validate the model signature and input contract before deployment.
# COMMAND ----------
# MAGIC %md
# MAGIC ## 6. Model quality review
# MAGIC
# MAGIC Review precision/recall trade-offs, ROC-AUC and average precision for imbalanced data, confusion matrix, calibration, segment-level performance and fairness risks. Set thresholds based on the business cost of false positives and false negatives.
