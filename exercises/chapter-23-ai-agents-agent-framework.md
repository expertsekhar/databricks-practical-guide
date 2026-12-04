# Chapter 23 Exercises — Databricks AI Agents and Agent Framework

Use GlobalMart's operations assistant as the scenario.

## Exercise 1 — Agent or workflow?
Compare a direct LLM call, a fixed RAG pipeline, a deterministic workflow and a model-driven agent. Identify which approach is appropriate for policy Q&A, inventory lookup, replenishment recommendation and purchase submission.

## Exercise 2 — Tool contract design
Define typed schemas for inventory lookup, policy search, replenishment calculation and purchase-request preparation. Specify required scopes, validation, error contracts, idempotency and output limits.

## Exercise 3 — Agent loop
Implement a bounded plan-act-observe loop. Add maximum steps, timeout, tool allowlist, argument validation, duplicate-call detection and a safe stop condition.

## Exercise 4 — MCP integration
Design an MCP server exposing read-only inventory and policy tools. Specify authentication, transport, tool discovery, scopes, server trust, versioning and audit requirements.

## Exercise 5 — Memory and session state
Separate active session state from durable memory. Define what may be retained, actor/tenant partitioning, retention, correction, deletion and sensitive-data exclusions.

## Exercise 6 — Human approval
Design a purchase-request flow in which the agent can prepare a draft but cannot approve or submit it. Define approver roles, request version binding, replay prevention and the authoritative approval record.

## Exercise 7 — Databricks deployment
Create an architecture using Agent Bricks, an approved framework, Unity Gateway, MCP/Unity Catalog tools, managed session or memory stores, MLflow tracing and Agent Runtime. Document service-principal grants.

## Exercise 8 — Agent evaluation
Create at least 30 cases covering successful tasks, tool errors, ambiguous requests, prompt injection, unauthorized access, looping, timeouts and approval bypass attempts. Score final answers and action trajectories.

## Exercise 9 — Production operations
Define SLOs and alert thresholds for task success, tool error rate, policy violations, latency, token cost, human escalation and endpoint availability. Describe incident containment and rollback.

## Suggested solution principles
- Prefer deterministic workflows where the process is known and fixed.
- Use agents when dynamic tool selection and iterative reasoning add measurable value.
- Enforce authorization in trusted services, not in prompt instructions.
- Keep read tools separate from state-changing tools.
- Require real human approval for consequential actions.
- Evaluate tool selection, arguments, trajectories, policy adherence, quality and cost.
