# Chapter 16 — Databricks Generative AI and LLM Applications

## Learning objectives
- Explain the Databricks generative AI application architecture.
- Invoke hosted foundation models or approved external LLM endpoints through governed interfaces.
- Design prompts and structured-output contracts for enterprise workflows.
- Build a retrieval-augmented generation (RAG) workflow over GlobalMart knowledge assets.
- Understand embedding models, vector search indexes and retrieval quality.
- Evaluate answer quality, groundedness, safety and operational performance.
- Apply governance, privacy, cost controls and observability to production LLM applications.

## Prerequisites
- Chapters 8–15: Unity Catalog, orchestration, streaming, MLflow and feature engineering
- Python, Spark DataFrames, SQL and REST/API fundamentals
- Familiarity with embeddings and transformer-based language models is helpful

## Workspace setup
Examples assume a Databricks workspace with access to an approved Model Serving endpoint and, where applicable, Vector Search. Endpoint names, model availability, region support, permissions and API payloads vary by workspace and product release. Replace all placeholders and confirm current API contracts before execution.

Do not place API keys, tokens, customer data or confidential prompts in source control. Use approved secret scopes or managed identity patterns. Confirm data classification and provider retention terms before sending enterprise content to any model endpoint.

## Notebook sequence
1. **LLM application foundations** — prompt design, endpoint invocation patterns, structured output and responsible-use controls.
2. **Enterprise RAG with Vector Search** — document preparation, chunking, embeddings, retrieval and grounded answer construction.
3. **Evaluation and production operations** — retrieval and response evaluation, safety checks, latency/cost monitoring and release governance.

## Architecture
The chapter separates source governance, retrieval, model inference and application orchestration. Vector Search is a retrieval component; it does not replace source access controls, document lifecycle management or answer evaluation.

## Version and execution note
Databricks Model Serving, Foundation Model APIs, Vector Search and AI evaluation capabilities evolve quickly. Treat API snippets that depend on a workspace endpoint or SDK version as configurable examples. Validate the installed SDK and current Databricks documentation in the target workspace. The notebooks are committed source assets and have not been executed against a live workspace.
