# Chapter 15 — Databricks Feature Engineering and Feature Store

## Learning objectives
By the end of this chapter, readers can:
- distinguish raw attributes, engineered features, feature tables and model inputs;
- design reusable customer and product features for GlobalMart;
- create governed, Unity Catalog-backed feature tables;
- construct point-in-time-correct training data without future-data leakage;
- understand offline and online feature serving patterns;
- monitor feature quality, freshness, drift and training-serving consistency.

## Prerequisites
- Chapters 5–8: Delta Lake, medallion architecture and Unity Catalog
- Chapter 14: MLflow experiment tracking and model lifecycle
- Working knowledge of PySpark DataFrames, SQL and basic machine learning

## Environment
Examples use Databricks notebooks, PySpark, Delta tables and Unity Catalog. The Feature Engineering API evolves; install/use the version supported by the target Databricks Runtime and workspace. Review the current Databricks documentation before enabling workspace-specific APIs or online stores.

Set the catalog and schema for your environment before running the examples. The notebooks use `gm_ch15_` object names and illustrative `main` catalog references. Replace storage paths, catalog names and permissions with approved values.

## Notebook sequence
1. **Feature engineering foundations** — build customer-level behavioural features from GlobalMart orders.
2. **Feature tables and point-in-time training** — persist features, define keys and construct leakage-safe training data.
3. **Offline/online serving and monitoring** — compare serving patterns, score batch data and implement operational checks.

## Important implementation note
The PySpark feature transformations and validation examples are designed to be adapted to a Databricks workspace. Calls to `FeatureEngineeringClient` are clearly marked and may require a compatible Feature Engineering client/runtime and Unity Catalog privileges. Online feature serving configuration is workspace-, cloud- and product-version-dependent; this chapter explains the deployment contract rather than assuming a universal endpoint-creation signature.

## Expected outcome
A governed GlobalMart customer feature dataset containing order frequency, lifetime spend, average basket value and recency, plus a point-in-time training design and an operational serving/monitoring plan.
