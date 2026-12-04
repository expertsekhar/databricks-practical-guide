# Databricks notebook source
# MAGIC %md
# MAGIC # Chapter 21.3 — GenAI Application Architecture and LLMOps
# MAGIC
# MAGIC Design the application lifecycle from prototype to governed production.

# COMMAND ----------
# MAGIC %md
# MAGIC ## 1. GlobalMart assistant architecture
# MAGIC
# MAGIC The application receives a user question, authenticates the caller, applies policy, retrieves approved context, invokes a model endpoint, validates the response and records operational telemetry. A production RAG retrieval layer is developed in the following chapter.

# COMMAND ----------
# MAGIC %md
# MAGIC ## 2. Core platform building blocks
# MAGIC - Foundation Model APIs or approved external/custom model endpoints.
# MAGIC - Model Serving for supported online inference deployments.
# MAGIC - AI Gateway / Unity Gateway capabilities where enabled for model access governance, routing, monitoring and policy controls.
# MAGIC - Unity Catalog for governed data and model assets.
# MAGIC - Agent Framework and MLflow tooling for application development, tracing and evaluation.
# MAGIC - Databricks AI Search (formerly Mosaic AI Vector Search) for retrieval workloads.
# MAGIC - Databricks Apps or another approved application runtime for the user interface.

# COMMAND ----------
# MAGIC %md
# MAGIC ## 3. Separate control plane and data plane
# MAGIC
# MAGIC The control plane defines approved models, endpoint access, policies, identity, prompt versions, evaluation gates and release approvals. The data plane handles user requests, retrieval, inference, response validation and telemetry.

# COMMAND ----------
# MAGIC %md
# MAGIC ## 4. Illustrative application request lifecycle

# COMMAND ----------
lifecycle = [
    (1,"Authenticate user","Identity provider / application"),
    (2,"Authorize request","Application policy and data permissions"),
    (3,"Retrieve context","Approved knowledge source or retrieval service"),
    (4,"Construct prompt","Versioned prompt and response contract"),
    (5,"Invoke model","Approved model endpoint"),
    (6,"Validate response","Schema, safety and grounding checks"),
    (7,"Return response","User interface with evidence references"),
    (8,"Record telemetry","Trace, latency, tokens, feedback and errors"),
]
display(spark.createDataFrame(lifecycle,["step","activity","control"]))

# COMMAND ----------
# MAGIC %md
# MAGIC ## 5. Production deployment checklist
# MAGIC - Define a named owner for the application, model, prompts and knowledge sources.
# MAGIC - Use service identities and least-privilege permissions.
# MAGIC - Keep credentials in approved secret management services.
# MAGIC - Apply request limits, timeouts, retries and rate controls.
# MAGIC - Validate inputs and outputs; treat retrieved content as untrusted.
# MAGIC - Log traces and metrics while minimising sensitive content in logs.
# MAGIC - Establish model fallback and graceful degradation behaviour.
# MAGIC - Define human escalation for consequential decisions.
# MAGIC - Version and test code, prompts, models, retrieval configuration and dependencies.
# MAGIC - Monitor quality drift, cost, latency, availability and user feedback.

# COMMAND ----------
# MAGIC %md
# MAGIC ## 6. Operational metrics
# MAGIC
# MAGIC Track request volume, success/error rate, p50/p95 latency, input/output tokens, cost per request, retrieval hit rate, groundedness, refusal rate, human escalation rate and user feedback. Segment metrics by application version and model endpoint.

# COMMAND ----------
# MAGIC %md
# MAGIC ## 7. Responsible AI operating model
# MAGIC
# MAGIC Classify use cases by impact and risk. Define permitted data, user disclosures, retention, human oversight, red-team tests, incident response and periodic review. A model response is not an authoritative business decision unless the surrounding process explicitly validates and authorizes that action.

# COMMAND ----------
# MAGIC %md
# MAGIC ## Key takeaways
# MAGIC Production GenAI requires a governed lifecycle. Model selection is only one component: identity, context, evaluation, release controls, observability, incident handling and human oversight are equally important.
