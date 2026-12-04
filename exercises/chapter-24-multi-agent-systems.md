# Chapter 24 Exercises — Multi-Agent Systems and Agentic Workflow Orchestration

Use GlobalMart's cross-functional stockout assessment as the running scenario.

## Exercise 1 — Architecture selection
For policy Q&A, inventory lookup, a fixed replenishment process and cross-functional stockout analysis, choose a single agent, deterministic workflow or multi-agent architecture. Justify the operational trade-offs.

## Exercise 2 — Specialist decomposition
Design inventory, customer-impact, policy and analytics agents. For each, define purpose, inputs, output schema, evidence requirements, allowed tools, permissions and failure states.

## Exercise 3 — Orchestrator design
Create a supervisor/router that decomposes a request and delegates to the minimum required specialists. Prevent arbitrary agent selection, circular delegation and unbounded recursion.

## Exercise 4 — Sequential and parallel execution
Implement a sequential flow where policy depends on inventory findings, and a parallel flow where customer impact and policy research run independently. Compare latency and failure behaviour.

## Exercise 5 — Fan-in and conflict resolution
Create test results in which specialists return missing, stale or conflicting values. Define when to retry, query an authoritative source, ask a clarifying question or return a partial answer.

## Exercise 6 — State and handoffs
Design a task envelope with correlation ID, actor, tenant, deadline, allowed capabilities, classification and expected schema. Explain which state is shared and which remains private to each agent.

## Exercise 7 — Reliability engineering
Design timeout, cancellation, bounded retry, idempotency and saga-compensation policies. Explain why a timeout on a remote side effect does not prove that the operation failed.

## Exercise 8 — Databricks deployment
Design a code-first multi-agent system using the current Agent Bricks CLI and Agent Runtime direction. Include app-to-app authentication, Unity Catalog grants, model access, MLflow tracing and durable task state. Verify current APIs before implementation.

## Exercise 9 — Security and red teaming
Test cross-agent privilege escalation, prompt injection, malicious tool output, unauthorized data access, circular delegation, excessive fan-out and approval bypass.

## Exercise 10 — Evaluation and operations
Build an evaluation set of at least 40 cases. Measure routing accuracy, delegation completeness, contract validity, groundedness, conflict resolution, policy adherence, p95 latency and cost per completed task.

## Suggested solution principles
- Use the smallest architecture that meets the business requirement.
- Give each agent one bounded responsibility and a typed contract.
- Enforce access at the tool and data boundary, not only in prompts.
- Parallelize only independent tasks.
- Treat multi-agent calls as distributed operations, not one transaction.
- Surface uncertainty, missing evidence and partial failure explicitly.
- Keep consequential actions behind trusted approval workflows.
