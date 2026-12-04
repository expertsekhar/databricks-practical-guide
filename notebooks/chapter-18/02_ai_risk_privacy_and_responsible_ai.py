# Databricks notebook source
# MAGIC %md
# MAGIC # Chapter 18.2 — AI Risk, Privacy and Responsible AI
# MAGIC
# MAGIC Assess AI use cases and implement controls for privacy, security, transparency, reliability and human oversight.

# COMMAND ----------
from pyspark.sql import functions as F
from pyspark.sql import types as T

# COMMAND ----------
# MAGIC %md
# MAGIC ## 1. Create an AI use-case inventory
# MAGIC
# MAGIC A use-case inventory records purpose, affected users, data, model, owner, impact and controls. Risk categories should follow the organization's approved framework and applicable law.

# COMMAND ----------
use_cases = [
    ("AI-001","Support response drafting","Customer support","Customer messages and order summaries","Human-reviewed draft","Medium","Customer Operations"),
    ("AI-002","Demand forecasting","Supply chain","Historical sales and inventory","Planning recommendation","Medium","Supply Chain"),
    ("AI-003","Automated refund execution","Customer support","Orders, payments and customer data","Financial transaction","High","Finance and Customer Operations"),
]
use_case_schema = T.StructType([
    T.StructField("use_case_id",T.StringType(),False),
    T.StructField("name",T.StringType(),False),
    T.StructField("business_area",T.StringType(),False),
    T.StructField("data_categories",T.StringType(),False),
    T.StructField("decision_type",T.StringType(),False),
    T.StructField("inherent_risk",T.StringType(),False),
    T.StructField("business_owner",T.StringType(),False),
])
use_case_df = spark.createDataFrame(use_cases,use_case_schema)
display(use_case_df)

# COMMAND ----------
# MAGIC %md
# MAGIC ## 2. Use-case risk assessment
# MAGIC
# MAGIC This weighted score is a workshop aid, not a legal classification or substitute for expert review.

# COMMAND ----------
risk_inputs = [
    ("AI-001",3,2,2,2,2),
    ("AI-002",2,2,2,2,1),
    ("AI-003",4,4,4,3,4),
]
risk_schema = T.StructType([
    T.StructField("use_case_id",T.StringType(),False),
    T.StructField("impact",T.IntegerType(),False),
    T.StructField("data_sensitivity",T.IntegerType(),False),
    T.StructField("autonomy",T.IntegerType(),False),
    T.StructField("scale",T.IntegerType(),False),
    T.StructField("reversibility_risk",T.IntegerType(),False),
])
risk_df = spark.createDataFrame(risk_inputs,risk_schema)
scored = risk_df.withColumn(
    "screening_score",
    F.col("impact") + F.col("data_sensitivity") + F.col("autonomy") + F.col("scale") + F.col("reversibility_risk")
)
display(scored)

# COMMAND ----------
# MAGIC %md
# MAGIC ## 3. Privacy-by-design controls
# MAGIC - Define the lawful/approved purpose and data minimisation requirement.
# MAGIC - Identify personal and sensitive data before ingestion or prompt construction.
# MAGIC - Mask, tokenise or exclude fields not required for the task.
# MAGIC - Define retention, deletion, access, correction and data-subject request workflows.
# MAGIC - Review cross-border processing, vendor terms and model-provider retention.
# MAGIC - Avoid production personal data in development and evaluation datasets.

# COMMAND ----------
# MAGIC %md
# MAGIC ## 4. Prompt injection and untrusted content
# MAGIC
# MAGIC Retrieved documents, user messages and tool outputs are data, not trusted instructions. Restrict tool privileges and validate every proposed action outside the model.

# COMMAND ----------
def validate_agent_proposal(proposal: dict, allowed_tools: set) -> dict:
    if not isinstance(proposal, dict):
        return {"allowed": False, "reason": "Proposal must be an object"}
    tool_name = proposal.get("tool")
    arguments = proposal.get("arguments")
    if tool_name not in allowed_tools:
        return {"allowed": False, "reason": "Tool is not allow-listed"}
    if not isinstance(arguments, dict):
        return {"allowed": False, "reason": "Arguments must be an object"}
    return {"allowed": True, "reason": "Continue to independent authorization checks"}

test_proposal = {"tool":"lookup_order","arguments":{"order_id":"GM-1001"}}
print(validate_agent_proposal(test_proposal, {"lookup_order","search_policy"}))

# COMMAND ----------
# MAGIC %md
# MAGIC ## 5. Responsible AI control register

# COMMAND ----------
controls = [
    ("Fairness","Test performance across relevant and lawful cohorts; investigate material disparities."),
    ("Transparency","Disclose AI assistance where required and explain limitations."),
    ("Reliability","Test accuracy, robustness, fallback and failure behaviour."),
    ("Privacy","Minimise data, restrict access and apply retention/deletion controls."),
    ("Security","Threat-model prompts, tools, endpoints, dependencies and data paths."),
    ("Human oversight","Require qualified review for consequential decisions."),
    ("Accountability","Assign an owner, maintain evidence and define escalation."),
]
display(spark.createDataFrame(controls,["principle","control_expectation"]))

# COMMAND ----------
# MAGIC %md
# MAGIC ## 6. Model and agent release gates
# MAGIC - Approved purpose, owner and risk tier.
# MAGIC - Data provenance, permissions and privacy review.
# MAGIC - Evaluation set, performance thresholds and limitations.
# MAGIC - Security testing, prompt-injection tests and tool authorization checks.
# MAGIC - Human oversight and escalation design.
# MAGIC - Monitoring, rollback, incident response and periodic reassessment.
# MAGIC
# MAGIC ## Key takeaways
# MAGIC Responsible AI is an operational discipline combining privacy, security, fairness, reliability, transparency and accountable human oversight.
