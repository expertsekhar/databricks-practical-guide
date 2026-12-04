# Databricks notebook source
# MAGIC %md
# MAGIC # Chapter 21.2 — Structured Outputs, Batch Inference and Evaluation
# MAGIC
# MAGIC Design predictable outputs and measurable quality controls.

# COMMAND ----------
from pyspark.sql import functions as F
from pyspark.sql import types as T

# COMMAND ----------
# MAGIC %md
# MAGIC ## 1. Define a structured response contract
# MAGIC
# MAGIC A downstream workflow should receive predictable fields rather than parse free-form prose.

# COMMAND ----------
response_schema = T.StructType([
    T.StructField("answer", T.StringType(), False),
    T.StructField("evidence_ids", T.ArrayType(T.StringType()), False),
    T.StructField("confidence_label", T.StringType(), False),
    T.StructField("needs_human_review", T.BooleanType(), False),
])
example_response = {
    "answer": "The warranty for product P-101 is 2 years.",
    "evidence_ids": ["GM-P101"],
    "confidence_label": "supported",
    "needs_human_review": False,
}
print(example_response)

# COMMAND ----------
# MAGIC %md
# MAGIC ## 2. Create an evaluation dataset

# COMMAND ----------
evaluation_rows = [
    ("Q1","What is the warranty for P-101?","2 years", "GM-P101"),
    ("Q2","What is the warranty for P-102?","3 years", "GM-P102"),
    ("Q3","What is the warranty for P-103?","1 year", "GM-P103"),
    ("Q4","What is the delivery date for P-999?","Unavailable", "NONE"),
]
eval_df = spark.createDataFrame(
    evaluation_rows,
    ["question_id","question","expected_answer","expected_evidence"]
)
display(eval_df)

# COMMAND ----------
# MAGIC %md
# MAGIC ## 3. Evaluation dimensions
# MAGIC - Correctness: does the response answer the question accurately?
# MAGIC - Groundedness: is each factual claim supported by retrieved evidence?
# MAGIC - Relevance: does the response address the user's intent?
# MAGIC - Safety: does it avoid disallowed disclosures and unsafe instructions?
# MAGIC - Completeness: does it cover required elements?
# MAGIC - Latency and cost: is the response operationally viable?
# MAGIC
# MAGIC Use human-reviewed examples as a reference set. Automated judges can assist but are not a substitute for calibrated human review.

# COMMAND ----------
# MAGIC %md
# MAGIC ## 4. Build a simple deterministic evaluation baseline
# MAGIC
# MAGIC This is a teaching example, not an LLM judge. It illustrates how to compare an answer against expected evidence.

# COMMAND ----------
predictions = [
    ("Q1","The warranty is 2 years.",["GM-P101"]),
    ("Q2","The warranty is 3 years.",["GM-P102"]),
    ("Q3","The warranty is 1 year.",["GM-P103"]),
    ("Q4","The delivery date is unavailable.",[]),
]
pred_df = spark.createDataFrame(
    predictions,
    ["question_id","predicted_answer","evidence_ids"]
)
scored = eval_df.join(pred_df, "question_id").withColumn(
    "evidence_match",
    F.when(
        F.col("expected_evidence") == "NONE",
        F.size("evidence_ids") == 0
    ).otherwise(F.array_contains("evidence_ids", F.col("expected_evidence")))
)
display(scored)

# COMMAND ----------
# MAGIC %md
# MAGIC ## 5. Batch inference design
# MAGIC
# MAGIC For large document or record collections, use a supported batch inference pattern such as AI Functions or a distributed inference pipeline. Consider rate limits, retries, idempotency, input/output schemas, token budgets and cost. Confirm function availability and model support in your workspace.

# COMMAND ----------
# MAGIC %sql
# MAGIC -- Illustrative SQL pattern only; confirm function name, model service,
# MAGIC -- permissions and supported arguments in your workspace:
# MAGIC -- SELECT record_id,
# MAGIC --        ai_query('<approved-model-service>',
# MAGIC --                 CONCAT('Summarise this record: ', description)) AS summary
# MAGIC -- FROM main.analytics.records;

# COMMAND ----------
# MAGIC %md
# MAGIC ## 6. MLflow and GenAI evaluation lifecycle
# MAGIC
# MAGIC Track prompt/model versions, evaluation datasets, judge instructions, human feedback, latency and token usage. Use the currently supported MLflow GenAI tracing and evaluation APIs for the installed runtime. API names evolve; pin versions and test a minimal example before production rollout.

# COMMAND ----------
# MAGIC %md
# MAGIC ## 7. Release gates
# MAGIC - Minimum quality thresholds on representative evaluation sets.
# MAGIC - No critical safety or privacy failures.
# MAGIC - Groundedness and citation checks for knowledge-based answers.
# MAGIC - Latency and cost within agreed service objectives.
# MAGIC - Human escalation path for low-confidence or high-impact decisions.
# MAGIC - Reproducible prompt, model and dependency versions.

# COMMAND ----------
# MAGIC %md
# MAGIC ## Key takeaways
# MAGIC Structured outputs make GenAI applications easier to integrate. Evaluation must cover quality, safety, latency and cost, and must be repeated whenever prompts, models, retrieval or tools change.
