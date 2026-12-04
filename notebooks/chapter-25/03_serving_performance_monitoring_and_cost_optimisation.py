# Databricks notebook source
# MAGIC %md
# MAGIC # Chapter 25.3 — Serving Performance, Monitoring and Cost Optimisation
# MAGIC
# MAGIC Engineer an inference service for predictable quality and latency.

# COMMAND ----------
# MAGIC %md
# MAGIC ## 1. Capacity planning fundamentals
# MAGIC
# MAGIC Serving capacity depends on request rate, model execution time, concurrency, payload size, model memory footprint, batching behaviour and scale-out characteristics. A useful first approximation is concurrent in-flight requests ≈ arrival rate (requests/second) × service time (seconds). Validate using representative load tests rather than treating this as a guaranteed capacity formula.

# COMMAND ----------
# MAGIC %md
# MAGIC ## 2. Estimate concurrency from workload assumptions

# COMMAND ----------
workload = [
    ("baseline", 8.0, 0.35),
    ("peak", 35.0, 0.50),
    ("promotion_spike", 70.0, 0.80),
]
rows = [(name, qps, latency, qps * latency) for name, qps, latency in workload]
display(spark.createDataFrame(rows, ["scenario", "arrival_rate_qps", "service_time_seconds", "estimated_in_flight_requests"]))

# COMMAND ----------
# MAGIC %md
# MAGIC ## 3. Latency budget
# MAGIC
# MAGIC End-to-end latency includes client/network time, gateway/authentication, queueing, model execution and response serialization. Establish separate budgets for p50, p95 and p99. Tail latency often dominates user experience under load.

# COMMAND ----------
latency_budget = [
    ("Client and network", 35),
    ("Authentication and routing", 20),
    ("Queueing", 25),
    ("Model execution", 180),
    ("Serialization and response", 20),
]
display(spark.createDataFrame(latency_budget, ["component", "budget_ms"]))

# COMMAND ----------
# MAGIC %md
# MAGIC ## 4. Load-test design
# MAGIC
# MAGIC Test a realistic distribution of payload sizes, arrival rates, concurrency and request mix. Warm the endpoint, ramp gradually, hold at steady state, test burst traffic and observe recovery. Do not benchmark from a single notebook cell and infer production capacity.

# COMMAND ----------
load_test_plan = [
    ("Smoke", "1-2 clients", "Validate contract and basic readiness"),
    ("Warm-up", "Gradual ramp", "Warm model and observe cold-start behaviour"),
    ("Steady state", "Expected peak QPS", "Measure throughput and percentile latency"),
    ("Burst", "Short elevated QPS", "Observe queueing and scale-out"),
    ("Soak", "Sustained representative load", "Detect memory leaks and degradation"),
    ("Recovery", "Return to baseline", "Confirm scale-in and error recovery"),
]
display(spark.createDataFrame(load_test_plan, ["phase", "load_profile", "objective"]))

# COMMAND ----------
# MAGIC %md
# MAGIC ## 5. Autoscaling and scale-to-zero trade-offs
# MAGIC - Scale-out improves throughput but may take time to add capacity.
# MAGIC - Scale-to-zero can reduce idle cost but introduces cold-start latency.
# MAGIC - A minimum warm capacity can protect latency-sensitive traffic.
# MAGIC - Larger workers can improve per-replica throughput but increase cost.
# MAGIC - Provisioning and concurrency controls vary by endpoint type and region.
# MAGIC
# MAGIC Production endpoints should be sized from measured demand and an explicit availability/latency SLO. Do not assume scale-to-zero guarantees immediate capacity when traffic returns.

# COMMAND ----------
# MAGIC %md
# MAGIC ## 6. Monitor operational and model metrics
# MAGIC
# MAGIC Operational metrics: request volume, error rate, p50/p95/p99 latency, queueing, concurrency, CPU/GPU and memory where exposed, endpoint state, scale events and cost.
# MAGIC
# MAGIC Model metrics: prediction distribution, feature distribution, missing values, out-of-range inputs, drift, delayed ground-truth quality, calibration and business outcomes.

# COMMAND ----------
metrics = [
    ("availability", "Successful health checks / total checks", "Platform"),
    ("request_error_rate", "Failed requests / total requests", "Platform"),
    ("p95_latency_ms", "95th percentile request duration", "Platform"),
    ("throughput_qps", "Completed requests per second", "Platform"),
    ("input_drift", "Change in feature distributions", "Model"),
    ("prediction_drift", "Change in prediction distribution", "Model"),
    ("delayed_mae", "MAE when actual outcomes become available", "Model"),
    ("cost_per_1000_predictions", "Serving cost / prediction volume", "FinOps"),
]
display(spark.createDataFrame(metrics, ["metric", "definition", "domain"]))

# COMMAND ----------
# MAGIC %md
# MAGIC ## 7. Security and resilience
# MAGIC - Use least-privilege endpoint permissions and machine identities.
# MAGIC - Apply workspace ingress controls and private networking where required.
# MAGIC - Keep secrets outside source code and model artifacts.
# MAGIC - Validate request size, feature ranges and schema.
# MAGIC - Set client deadlines and bounded retries with jitter.
# MAGIC - Use circuit breakers and controlled fallback behaviour.
# MAGIC - Avoid logging credentials or unnecessary personal data.
# MAGIC - Separate development, staging and production endpoints and grants.

# COMMAND ----------
# MAGIC %md
# MAGIC ## 8. Cost optimisation
# MAGIC - Match CPU/GPU workload type to model requirements.
# MAGIC - Measure cost per successful prediction, not only endpoint uptime.
# MAGIC - Right-size concurrency and provisioned capacity.
# MAGIC - Use scale-to-zero only where cold starts meet the product SLO.
# MAGIC - Reduce model size and preprocessing overhead where quality permits.
# MAGIC - Use batch inference for non-interactive workloads.
# MAGIC - Cache only when inputs, freshness and privacy rules allow.
# MAGIC - Track traffic by caller, model version and business use case.

# COMMAND ----------
# MAGIC %md
# MAGIC ## 9. Production readiness checklist
# MAGIC - Versioned model with signature, example and reproducible dependencies.
# MAGIC - Offline evaluation and model approval completed.
# MAGIC - Endpoint access and OAuth identity tested.
# MAGIC - Smoke, load, soak and failure tests completed.
# MAGIC - Latency, availability and error SLOs defined.
# MAGIC - Monitoring, alerting and incident ownership assigned.
# MAGIC - Rollback and endpoint update strategy rehearsed.
# MAGIC - Model quality and drift monitoring operational.
# MAGIC - Cost budget and usage attribution configured.
# MAGIC
# MAGIC ## Key takeaways
# MAGIC Model serving is an always-on production service. Optimise the full inference path, measure tail latency, validate scaling behaviour, monitor model quality and operate within explicit reliability and cost objectives.
