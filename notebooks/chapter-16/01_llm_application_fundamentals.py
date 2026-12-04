# Databricks notebook source
# MAGIC %md
# MAGIC # Chapter 16.1 — LLM Application Foundations
# MAGIC
# MAGIC Explore enterprise LLM application patterns: task framing, prompt contracts, endpoint invocation, structured output and responsible-use checks. Use an approved endpoint and non-sensitive test content.

# COMMAND ----------
import json
from typing import Any, Dict

# COMMAND ----------
# MAGIC %md
# MAGIC ## 1. Define the GlobalMart business task
# MAGIC
# MAGIC Example: summarise a customer support case for an operations analyst. The model must not invent policy, order status or refund eligibility.

# COMMAND ----------
system_instructions = """You are an assistant for GlobalMart operations.
Use only facts supplied in the case context.
If a required fact is missing, say that it is not available.
Do not infer refund approval or make commitments.
Return concise, structured output for an operations analyst."""

case_context = {
    "case_id": "CASE-1007",
    "customer_message": "My order arrived later than promised. Please explain the delay.",
    "order_status": "DELIVERED",
    "promised_delivery_date": "2025-02-10",
    "actual_delivery_date": "2025-02-12",
    "approved_policy_excerpt": "Delivery exceptions are reviewed by customer support. Compensation is not automatic."
}

# COMMAND ----------
# MAGIC %md
# MAGIC ## 2. Build a prompt with explicit boundaries

# COMMAND ----------
user_prompt = f"""Analyse this support case using only the supplied data.

CASE CONTEXT:
{json.dumps(case_context, ensure_ascii=False)}

Return a JSON object with these keys:
- summary
- verified_facts (array of strings)
- missing_information (array of strings)
- suggested_next_step
- policy_caution

Do not claim that compensation is approved."""
print(user_prompt)

# COMMAND ----------
# MAGIC %md
# MAGIC ## 3. Invoke a Databricks Model Serving endpoint
# MAGIC
# MAGIC Use an endpoint approved by your workspace administrator. Authentication should use the notebook's supported identity/credential flow; never hard-code a personal access token in a notebook.

# COMMAND ----------
# MAGIC %python
# MAGIC # Example REST pattern. Replace the workspace URL and endpoint name.
# MAGIC # Prefer the current Databricks SDK or workspace-native authentication
# MAGIC # where available. Confirm the endpoint's request schema before use.
# MAGIC #
# MAGIC # import requests
# MAGIC # from databricks.sdk import WorkspaceClient
# MAGIC # w = WorkspaceClient()
# MAGIC # endpoint_name = "YOUR_APPROVED_CHAT_ENDPOINT"
# MAGIC # response = w.serving_endpoints.query(
# MAGIC #     name=endpoint_name,
# MAGIC #     inputs=[{"role": "user", "content": user_prompt}]
# MAGIC # )
# MAGIC # display(response)

# COMMAND ----------
# MAGIC %md
# MAGIC ## 4. Validate structured output
# MAGIC
# MAGIC Treat model output as untrusted input. Parse it, validate its schema and reject unsupported claims before downstream actions.

# COMMAND ----------
from pyspark.sql import types as T

response_schema = T.StructType([
    T.StructField("summary", T.StringType(), False),
    T.StructField("verified_facts", T.ArrayType(T.StringType()), False),
    T.StructField("missing_information", T.ArrayType(T.StringType()), False),
    T.StructField("suggested_next_step", T.StringType(), False),
    T.StructField("policy_caution", T.StringType(), False),
])

# A deterministic mock response allows schema validation without calling a model.
mock_response = {
    "summary": "The order was delivered two days after the promised date.",
    "verified_facts": [
        "Promised delivery date: 2025-02-10",
        "Actual delivery date: 2025-02-12",
        "The order status is DELIVERED"
    ],
    "missing_information": ["Carrier exception reason"],
    "suggested_next_step": "Check the carrier tracking event and explain the delay.",
    "policy_caution": "Compensation is not automatic and has not been approved."
}
parsed = response_schema.fromJson if hasattr(response_schema, "fromJson") else None
assert set(mock_response.keys()) == {field.name for field in response_schema.fields}
print(json.dumps(mock_response, indent=2))

# COMMAND ----------
# MAGIC %md
# MAGIC ## 5. Responsible-use controls
# MAGIC - Minimise personal and confidential data in prompts.
# MAGIC - Enforce source-level permissions before retrieval.
# MAGIC - Treat retrieved documents and user inputs as untrusted content.
# MAGIC - Require human approval for refunds, financial adjustments and other consequential actions.
# MAGIC - Log endpoint, model/version, prompt-template version, latency and token usage where supported.
# MAGIC - Apply output validation, refusal handling and escalation paths.
# MAGIC
# MAGIC ## Key takeaways
# MAGIC An enterprise LLM application is more than a model call. It needs controlled context, explicit task boundaries, output validation, identity controls and measurable quality.
