# Chapter 25 — Databricks Model Serving and Real-Time AI Inference

## Learning objectives
- Explain the Model Serving architecture and supported inference modes.
- Package custom models with MLflow, signatures, examples and dependencies.
- Register and govern model versions in Unity Catalog.
- Deploy custom models and foundation model endpoints.
- Invoke endpoints through REST, SDK and SQL patterns.
- Design online inference contracts, error handling and client resilience.
- Optimise concurrency, scaling, latency, throughput and cost.
- Monitor endpoint health, model quality, drift and operational SLOs.

## GlobalMart scenario
GlobalMart wants to predict near-term product demand and expose a low-latency prediction API to its replenishment application. The chapter develops a small synthetic demand model, packages it with MLflow, outlines registration and deployment, invokes an endpoint and designs an operational monitoring plan.

## Notebook sequence
1. Model packaging, MLflow signatures and Unity Catalog registration.
2. Endpoint deployment, invocation patterns and application integration.
3. Performance, scaling, monitoring, security and cost optimisation.

## Databricks platform notes
Databricks Model Serving deploys custom MLflow models as managed APIs on CPU or GPU compute. Unity Catalog registration is the recommended governance path. Foundation Model APIs and external model endpoints are separate serving patterns for LLM workloads. A custom model endpoint can be invoked using the REST API, MLflow Deployments SDK or SQL ai_query where supported. Production authentication should use supported OAuth machine-to-machine patterns; endpoint and route-optimised authentication requirements differ. Validate the exact workspace, region, runtime, model signature and endpoint configuration before deployment.

## Execution note
The notebooks include synthetic data and model packaging examples. Endpoint creation and invocation are deployment templates and require a configured Databricks workspace, registered model, permissions and secrets. No live endpoint was created or tested.
