# Chapter 21 — Databricks Generative AI, Mosaic AI and LLM Applications

## Learning objectives
- Explain the enterprise GenAI application lifecycle on Databricks.
- Compare hosted foundation model access, external model endpoints and custom model deployment.
- Design prompt templates and structured-output workflows.
- Understand retrieval-augmented generation (RAG), embeddings and vector retrieval.
- Evaluate answer quality, groundedness, safety, latency and cost.
- Apply governance and operational controls to LLM applications.

## GlobalMart scenario
GlobalMart wants an internal product and policy assistant that answers employee questions from approved product, operations and policy knowledge. The chapter introduces the model interaction layer and application patterns; the next RAG-focused chapter will build the retrieval pipeline in greater depth.

## Notebook sequence
1. GenAI foundations, model access and prompt engineering.
2. Structured outputs, batch inference and evaluation patterns.
3. Application architecture, deployment and LLMOps controls.

## Platform terminology and availability
Databricks product names and capabilities evolve. This chapter uses current concepts such as Foundation Model APIs, Model Serving, AI Gateway/Unity Gateway where available, Agent Framework, MLflow evaluation and Databricks AI Search (formerly Mosaic AI Vector Search). The exact interface, model catalogue, endpoint configuration, region support and API surface depend on workspace cloud, region, account entitlements and runtime versions. Verify the current workspace documentation before deployment.

The notebooks are instructional source assets and have not been executed in a live Databricks workspace.
