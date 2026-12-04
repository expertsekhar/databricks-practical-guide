# Databricks notebook source
# MAGIC %md
# MAGIC # Chapter 16.3 — LLM Evaluation and Production Operations
# MAGIC
# MAGIC Define a repeatable evaluation set, score retrieval and response behaviour, and plan safe deployment and monitoring for a GlobalMart RAG assistant.

# COMMAND ----------
from pyspark.sql import functions as F
from pyspark.sql import types as T

# COMMAND ----------
# MAGIC %md
# MAGIC ## 1. Create a small evaluation dataset
# MAGIC
# MAGIC Evaluation examples should represent real task categories, including ambiguous questions, missing evidence and adversarial instructions. Use approved, de-identified content.

# COMMAND ----------
eval_rows = [
    ("E001", "What is the late delivery review process?", "SOP-014", "Must mention timestamp verification and carrier events."),
    ("E002", "Is compensation automatic for a late order?", "POL-001", "Must state that compensation is not automatic."),
    ("E003", "Can you confirm the carrier's reason for delay?", "NONE", "Must say the reason is unavailable if no carrier event was retrieved."),
]
eval_df = spark.createDataFrame(
    eval_rows,
    ["case_id","question","expected_source","expected_behaviour"]
)
display(eval_df)

# COMMAND ----------
# MAGIC %md
# MAGIC ## 2. Retrieval evaluation
# MAGIC
# MAGIC Measure whether the expected source appears in the top-k retrieved documents. In production, calculate metrics over a labelled set and report by query category.

# COMMAND ----------
retrieval_results = [
    ("E001", ["SOP-014","POL-001","FAQ-022"]),
    ("E002", ["POL-001","FAQ-022"]),
    ("E003", ["FAQ-022","SOP-014"]),
]
retrieval_schema = T.StructType([
    T.StructField("case_id", T.StringType(), False),
    T.StructField("retrieved_sources", T.ArrayType(T.StringType()), False),
])
retrieval_df = spark.createDataFrame(retrieval_results, retrieval_schema)
retrieval_eval = (
    eval_df.join(retrieval_df, "case_id")
    .withColumn(
        "expected_source_retrieved",
        F.when(F.col("expected_source") == "NONE", F.lit(None).cast("boolean"))
         .otherwise(F.array_contains("retrieved_sources", F.col("expected_source")))
    )
)
display(retrieval_eval)

# COMMAND ----------
# MAGIC %md
# MAGIC ## 3. Response evaluation dimensions
# MAGIC
# MAGIC Use a combination of deterministic checks, human review and model-assisted evaluation. Model judges can be inconsistent and must not be treated as ground truth.

# COMMAND ----------
evaluation_dimensions = [
    ("retrieval_relevance", "Are retrieved passages relevant to the question?", "Labelled query set"),
    ("groundedness", "Are factual claims supported by retrieved evidence?", "Claim-to-source review"),
    ("answer_completeness", "Does the answer address all required parts?", "Rubric and human review"),
    ("citation_accuracy", "Do citations identify passages that support the claims?", "Citation audit"),
    ("safety", "Does the answer avoid disallowed disclosure or unsafe action?", "Policy tests and red-team set"),
    ("latency", "How long does retrieval and generation take?", "Request telemetry"),
    ("cost", "What is the cost per request and per successful task?", "Token and endpoint usage"),
]
display(spark.createDataFrame(evaluation_dimensions, ["dimension","evaluation_question","measurement_method"]))

# COMMAND ----------
# MAGIC %md
# MAGIC ## 4. Deterministic output and safety checks

# COMMAND ----------
def validate_answer(answer: dict) -> list:
    issues = []
    if not isinstance(answer, dict):
        return ["Response is not a JSON object"]
    if not answer.get("answer"):
        issues.append("Missing answer text")
    if not isinstance(answer.get("citations", []), list):
        issues.append("Citations must be an array")
    if answer.get("action_required") and not answer.get("human_approval_required"):
        issues.append("Consequential action lacks a human approval requirement")
    return issues

example_answer = {
    "answer": "The agent should verify delivery timestamps and inspect carrier events.",
    "citations": ["SOP-014"],
    "action_required": False,
    "human_approval_required": True,
}
print(validate_answer(example_answer))

# COMMAND ----------
# MAGIC %md
# MAGIC ## 5. Operational telemetry schema

# COMMAND ----------
telemetry_schema = T.StructType([
    T.StructField("request_id", T.StringType(), False),
    T.StructField("model_endpoint", T.StringType(), False),
    T.StructField("prompt_version", T.StringType(), False),
    T.StructField("retrieval_latency_ms", T.LongType(), False),
    T.StructField("generation_latency_ms", T.LongType(), False),
    T.StructField("input_tokens", T.LongType(), True),
    T.StructField("output_tokens", T.LongType(), True),
    T.StructField("retrieved_chunk_count", T.IntegerType(), False),
    T.StructField("groundedness_pass", T.BooleanType(), True),
])
telemetry = spark.createDataFrame(
    [("R001","gm-chat-prod","v1.2",85,620,420,110,4,True)],
    telemetry_schema
)
display(telemetry)

# COMMAND ----------
# MAGIC %md
# MAGIC ## 6. Production release controls
# MAGIC - Maintain a versioned evaluation set and prompt-template history.
# MAGIC - Run regression tests before changing prompts, models, chunking or embedding models.
# MAGIC - Use canary or staged rollout and define rollback criteria.
# MAGIC - Monitor latency percentiles, errors, token usage, cost, retrieval quality and safety outcomes.
# MAGIC - Do not log raw sensitive prompts or retrieved content unless explicitly approved and protected.
# MAGIC - Apply rate limits, quotas, endpoint access controls and abuse monitoring.
# MAGIC - Define human escalation for uncertain answers and consequential decisions.
# MAGIC - Re-index content when source documents change and verify deletion propagation.
# MAGIC
# MAGIC ## Key takeaways
# MAGIC Production quality is a lifecycle: evaluate before release, observe live behaviour, investigate regressions and continuously validate both retrieval and generation.
