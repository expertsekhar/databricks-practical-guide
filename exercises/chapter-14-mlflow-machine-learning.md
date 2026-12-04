# Chapter 14 Exercises — Databricks Machine Learning and MLflow

Use the GlobalMart repeat-purchase use case. The target is whether a customer places another order in a defined 30-day outcome window after a fixed observation period.

## Exercise 1 — Define the prediction problem

1. Define the prediction timestamp and observation window.
2. Define the 30-day outcome window and positive label.
3. List candidate features available strictly before the prediction timestamp.
4. Identify potential target leakage and proxy variables.
5. Define the business action enabled by a prediction and the cost of false positives/negatives.

**Deliverable:** ML problem statement and feature/label specification.

## Exercise 2 — Prepare a point-in-time-correct dataset

Build customer-level features such as order count, recency, lifetime spend and average basket value. Use historical data only, document the feature timestamp and create a time-based train/validation/test split.

**Deliverable:** versioned training dataset with a reproducible split.

## Exercise 3 — Track experiments with MLflow

Train a baseline classifier. Log parameters, metrics, model artifact, input example and model signature. Record the source revision and dataset version. Compare at least two model configurations.

**Deliverable:** MLflow experiment with reproducible candidate runs.

## Exercise 4 — Evaluate model quality

Report precision, recall, F1, ROC-AUC, average precision and confusion matrix. Evaluate threshold choices against business costs. Review segment-level performance and calibration where relevant.

**Deliverable:** model evaluation report and threshold recommendation.

## Exercise 5 — Register a model in Unity Catalog

1. Create or select a governed catalog and schema.
2. Register an approved model with a three-level name.
3. Apply least-privilege access to the model.
4. Record version, signature, source revision and training data version.
5. Assign a deployment alias only after review approval.

**Deliverable:** registered model and approval record.

## Exercise 6 — Batch scoring

Load a governed feature snapshot, resolve a reviewed model version, score customers and write results to Delta. Record scoring timestamp and concrete model version. Make the write idempotent and reconcile row counts.

**Deliverable:** repeatable batch scoring workflow.

## Exercise 7 — Online serving design

Design a Model Serving endpoint integration for a customer application. Specify authentication, request schema, latency SLO, throughput, autoscaling, logging policy, monitoring and rollback.

**Deliverable:** serving architecture and operational checklist.

## Exercise 8 — Monitoring and retraining governance

Define monitoring for feature drift, score distribution, data quality, latency and eventual outcome performance. Establish a review process for retraining and model promotion.

**Deliverable:** model monitoring and retraining policy.

## Review questions

1. Why must features be point-in-time correct?
2. What is target leakage, and how can a time-based split reduce it?
3. What does MLflow track in an experiment?
4. Why should model selection consider business costs beyond ROC-AUC?
5. What is the role of a model signature?
6. How does Unity Catalog model governance differ from an unmanaged artifact location?
7. Why are aliases mutable while model version numbers are immutable references?
8. What lineage should be stored with a prediction?
9. What is the difference between batch inference and online serving?
10. Which signals should trigger model review rather than automatic retraining?

## Suggested solution principles

- Define the label and feature timestamps before writing feature code.
- Preserve dataset, code and configuration lineage for each run.
- Compare candidates under the same split and evaluation protocol.
- Register only reviewed candidates and use least-privilege model permissions.
- Store concrete model version and feature snapshot with prediction outputs.
- Monitor both operational health and eventual business outcomes.
