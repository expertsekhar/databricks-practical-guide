# Chapter 25 Exercises — Databricks Model Serving and Real-Time AI Inference

Use GlobalMart's demand prediction service as the running scenario.

## Exercise 1 — Serving architecture
Compare batch inference, real-time custom model serving, Foundation Model APIs and external model endpoints. Choose the right pattern for overnight replenishment, interactive inventory lookup and conversational support.

## Exercise 2 — Model packaging
Train a model, log it with MLflow, add an input example and signature, record dependencies and register a version in Unity Catalog. Explain how you would reproduce the artifact.

## Exercise 3 — Input/output contract
Design a versioned request/response schema with request ID, SKU, feature values, prediction, model version and response metadata. Define validation and compatibility rules.

## Exercise 4 — Endpoint deployment
Create a deployment plan for a custom model endpoint. Include supported region checks, identity, model permissions, compute selection, concurrency and readiness verification.

## Exercise 5 — Invocation
Implement a REST client using secure OAuth credentials. Add deadlines, request IDs, bounded retries for transient errors and safe handling of 400, 401, 403, 429 and 5xx responses.

## Exercise 6 — SQL inference
Where supported, invoke the endpoint from SQL using ai_query. Compare SQL inference with direct REST calls for latency, governance, batch processing and application integration.

## Exercise 7 — Capacity and latency
Assume an application receives 40 requests per second and mean service time is 0.4 seconds. Estimate concurrent in-flight requests. Design a load test that validates capacity and p95 latency under a burst.

## Exercise 8 — Scale-to-zero decision
Compare scale-to-zero and warm capacity for a business-critical inventory application. Quantify the trade-off between cold-start latency, availability expectations and idle cost.

## Exercise 9 — Monitoring and drift
Define dashboards and alerts for endpoint availability, error rate, p95/p99 latency, throughput, feature drift, prediction drift, delayed model quality and cost per 1,000 predictions.

## Exercise 10 — Production readiness
Prepare a release checklist covering model lineage, permissions, secrets, endpoint access, load testing, SLOs, rollback, monitoring, cost controls and operational ownership.

## Suggested solution principles
- Treat the endpoint as a production service, not a notebook demo.
- Register and govern model artifacts in Unity Catalog.
- Use model signatures and explicit input contracts.
- Prefer OAuth machine-to-machine identity for production where supported.
- Load-test with realistic traffic and monitor tail latency.
- Choose scale-to-zero based on the user-facing latency requirement.
- Track model quality and business outcomes after deployment.
