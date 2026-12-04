# Chapter 17 — Databricks AI Agents and Agent Frameworks

## Learning objectives
- Explain the difference between a prompt workflow, RAG application and tool-using agent.
- Design an agent with a bounded objective, typed inputs, tools and explicit stopping conditions.
- Implement a deterministic agent loop with tool routing and validation.
- Connect agents to governed enterprise capabilities such as Unity Catalog functions and approved APIs.
- Understand multi-agent orchestration patterns and when not to use them.
- Evaluate tool selection, task completion, groundedness, safety and latency.
- Apply tracing, human approval, least privilege and operational controls.

## Prerequisites
- Chapter 8: Unity Catalog and governance
- Chapter 16: LLM applications, RAG and evaluation
- Python functions, JSON, REST APIs and basic distributed systems concepts

## Workspace setup
Examples are designed to be adapted to Databricks. Agent framework APIs, model endpoint interfaces, Unity Catalog function integration, MLflow tracing and deployment features evolve. Confirm the installed Databricks SDK, MLflow and agent-related package versions before enabling workspace-specific cells.

Do not give an agent broad credentials or unrestricted SQL access. Use narrowly scoped tools, validate arguments, enforce authorization in the tool implementation and require human approval for consequential actions. Never commit tokens or secrets.

## Notebook sequence
1. **Agent architecture and tool calling** — build a transparent agent loop with typed tool contracts, bounded iterations and deterministic test cases.
2. **Governed enterprise tools and orchestration** — design Unity Catalog and API tool integrations, handoffs and multi-agent boundaries.
3. **Evaluation, tracing and production controls** — measure agent behaviour, instrument runs, implement approval gates and define release criteria.

## GlobalMart scenario
A support operations agent can retrieve delivery policy, inspect an order summary and prepare a suggested customer response. It cannot issue refunds, change an order or promise compensation. Any consequential action must be approved and executed through a separately authorized business workflow.

## Version note
Databricks Agent Framework, MLflow tracing/evaluation, model serving and Unity Catalog capabilities are version- and workspace-dependent. The notebooks distinguish portable Python patterns from deployment templates requiring current workspace documentation. These source assets are committed but have not been executed in a live Databricks workspace.
