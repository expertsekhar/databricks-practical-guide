# Databricks notebook source
# MAGIC %md
# MAGIC # Chapter 25.2 — Endpoint Deployment, Invocation and Application Integration
# MAGIC
# MAGIC Expose GlobalMart demand predictions through a managed inference API.

# COMMAND ----------
# MAGIC %md
# MAGIC ## 1. Endpoint architecture
# MAGIC
# MAGIC An online request reaches an authenticated endpoint, is validated against the model input contract, executes model inference and returns a structured response. The client should apply timeouts, bounded retries for transient failures and correlation IDs.

# COMMAND ----------
# MAGIC %md
# MAGIC ## 2. Endpoint deployment considerations
# MAGIC - Register the model in Unity Catalog and select an approved model version.
# MAGIC - Create a serving endpoint in a supported workspace region.
# MAGIC - Choose CPU/GPU workload type and concurrency based on measured load.
# MAGIC - Configure scale-to-zero only where cold starts are acceptable.
# MAGIC - Grant endpoint access to the calling application identity.
# MAGIC - Use OAuth machine-to-machine authentication for production where supported.
# MAGIC - Test endpoint readiness and model compatibility before routing production traffic.

# COMMAND ----------
# MAGIC %md
# MAGIC ## 3. Illustrative endpoint deployment using REST
# MAGIC
# MAGIC Endpoint creation schemas can evolve. Prefer the current Databricks SDK, UI or REST API reference for the target workspace. The payload below is intentionally not executed.

# COMMAND ----------
# MAGIC %python
# MAGIC # Example REST endpoint creation is environment-specific.
# MAGIC # Configure the endpoint using the current serving-endpoints API schema.
# MAGIC # Do not paste personal access tokens into notebooks or source control.
# MAGIC #
# MAGIC # Recommended operational sequence:
# MAGIC # 1. Validate model version and permissions.
# MAGIC # 2. Create/update endpoint configuration.
# MAGIC # 3. Poll endpoint state until READY or record a failure.
# MAGIC # 4. Send smoke-test requests.
# MAGIC # 5. Enable application traffic after validation.

# COMMAND ----------
# MAGIC %md
# MAGIC ## 4. Invoke a custom model endpoint with REST
# MAGIC
# MAGIC The standard invocation route for a custom model is POST /serving-endpoints/{endpoint-name}/invocations. Use an OAuth token in production where supported. Keep credentials in a secret manager and never log authorization headers.

# COMMAND ----------
# MAGIC %python
# MAGIC import os
# MAGIC import requests
# MAGIC
# MAGIC # Configure these values through a secret manager or secure environment.
# MAGIC # workspace_host = dbutils.secrets.get("serving", "workspace-host")
# MAGIC # oauth_token = dbutils.secrets.get("serving", "oauth-token")
# MAGIC # endpoint_name = "globalmart-demand-endpoint"
# MAGIC #
# MAGIC # url = f"{workspace_host.rstrip('/')}/serving-endpoints/{endpoint_name}/invocations"
# MAGIC # headers = {
# MAGIC #     "Authorization": f"Bearer {oauth_token}",
# MAGIC #     "Content-Type": "application/json",
# MAGIC # }
# MAGIC # payload = {"dataframe_records": [{
# MAGIC #     "on_hand": 4.0, "avg_daily_sales": 3.0,
# MAGIC #     "lead_time_days": 7.0, "price": 28.0
# MAGIC # }]}
# MAGIC # response = requests.post(url, headers=headers, json=payload, timeout=30)
# MAGIC # response.raise_for_status()
# MAGIC # print(response.json())

# COMMAND ----------
# MAGIC %md
# MAGIC ## 5. SQL inference with ai_query
# MAGIC
# MAGIC Where supported for the endpoint type, workspace region and runtime, SQL ai_query can invoke a served model from a query. The exact signature and permissions must be checked against the current SQL reference.

# COMMAND ----------
# MAGIC %sql
# MAGIC -- Illustrative only: verify the current ai_query syntax for your model endpoint.
# MAGIC -- SELECT ai_query(
# MAGIC --   'globalmart-demand-endpoint',
# MAGIC --   named_struct(
# MAGIC --     'on_hand', 4.0,
# MAGIC --     'avg_daily_sales', 3.0,
# MAGIC --     'lead_time_days', 7.0,
# MAGIC --     'price', 28.0
# MAGIC --   )
# MAGIC -- ) AS demand_prediction;

# COMMAND ----------
# MAGIC %md
# MAGIC ## 6. Application integration contract
# MAGIC
# MAGIC Define a stable application API independent of model internals. Include request ID, SKU, feature payload, model version and response metadata. Validate input types/ranges before calling the endpoint and avoid exposing raw stack traces to clients.

# COMMAND ----------
def validate_prediction_request(payload: dict) -> tuple[bool, str]:
    required = {"on_hand", "avg_daily_sales", "lead_time_days", "price"}
    if set(payload) != required:
        return False, "Request must contain exactly the required feature fields"
    for key, value in payload.items():
        if not isinstance(value, (int, float)) or value < 0:
            return False, f"Invalid non-negative numeric feature: {key}"
    return True, "valid"

sample_request = {
    "on_hand": 4.0, "avg_daily_sales": 3.0,
    "lead_time_days": 7.0, "price": 28.0
}
print(validate_prediction_request(sample_request))

# COMMAND ----------
# MAGIC %md
# MAGIC ## 7. Error handling
# MAGIC - 400: reject invalid input; do not retry.
# MAGIC - 401/403: fix identity or permissions; do not retry blindly.
# MAGIC - 429: respect rate limits and retry with bounded backoff.
# MAGIC - 5xx/network timeout: retry only when safe and within the request deadline.
# MAGIC - Endpoint not ready: fail closed or route to an approved fallback.
# MAGIC - Record request ID, endpoint/model version, latency and outcome without logging secrets.
# MAGIC
# MAGIC ## Key takeaways
# MAGIC A production inference API requires more than an endpoint URL. The application contract, authentication, input validation, readiness checks, timeouts and error handling are part of the serving design.
