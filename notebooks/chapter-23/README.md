# Chapter 23 — Databricks AI Agents and Agent Framework

## Learning objectives
- Distinguish an agent from a single LLM call or a fixed RAG chain.
- Design an agent loop with model reasoning, tools, observations and bounded iteration.
- Implement narrowly scoped business tools and explicit authorization boundaries.
- Understand MCP, Unity Catalog functions, Genie agents and external APIs as tool sources.
- Manage session state, durable memory, retries and human approval.
- Evaluate, trace, deploy and govern enterprise agents.

## GlobalMart scenario
GlobalMart introduces an operations assistant that can answer questions using approved knowledge, look up product availability, calculate a replenishment recommendation and prepare—but not autonomously submit—a purchase request. Inventory updates and purchase approvals remain protected actions requiring explicit authorization and human approval.

## Notebook sequence
1. Agent architecture, tool contracts and a deterministic agent loop.
2. Multi-step orchestration, MCP patterns, memory and human approval.
3. Evaluation, tracing, deployment and governance with Databricks.

## Current Databricks platform direction
Agent Bricks is the Databricks agent developer platform for code-first agents. It supports framework-agnostic agent code, model access through Unity Gateway, tools and MCP servers, managed memory and sessions, MLflow tracing/evaluation, and deployment to Agent Runtime on Databricks Apps. The Agent Bricks CLI is documented as Experimental; commands and APIs may change. Follow current Agent Bricks documentation rather than assuming legacy agent-serving templates remain the recommended path.

Databricks documentation distinguishes the agent framework/harness, agent server and agent runtime. DurableAgentServer is recommended for new CLI-created agents; Model Serving remains relevant for existing deployments and supported patterns. Resource permissions for the deployed app's service principal must be explicit. Confirm current cloud, region and account availability before implementation.

## Execution note
The notebooks use deterministic Python tool-loop examples that can be understood without model credentials. Databricks deployment and SDK snippets are illustrative, commented templates. No live agent deployment or workspace execution has been performed.
