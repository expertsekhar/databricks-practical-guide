# Chapter 17 Exercises — Databricks AI Agents and Agent Frameworks

Use the GlobalMart support operations scenario. The agent may read order summaries and approved policies and draft responses. It may not execute refunds, alter orders or make commitments.

## Exercise 1 — Workflow or agent?
For each scenario, decide whether a deterministic workflow, RAG chain or tool-using agent is appropriate:
- retrieve the latest delivery policy and summarise it;
- inspect an order, check policy and draft a response;
- issue a refund after an authorized manager approves it;
- investigate a complex case requiring several independent systems.

Explain the trade-offs in latency, reliability, cost and auditability.

## Exercise 2 — Tool contract design
Define JSON schemas and implementation contracts for:
- order summary lookup;
- carrier event lookup;
- policy retrieval;
- refund proposal creation.

For each tool specify identity, authorization, input validation, output minimisation, timeout, retry behaviour, idempotency and audit requirements.

## Exercise 3 — Build a bounded agent loop
Implement a controller that:
1. accepts a support request;
2. allows only registered tools;
3. validates arguments against schemas;
4. limits the number of tool calls and model turns;
5. handles missing records and tool failures;
6. stops when it has sufficient evidence or requires human review.

Test malformed arguments, unknown tools, repeated tool failures and attempts to exceed the step limit.

## Exercise 4 — Unity Catalog and external tools
Design a governed tool integration using a Unity Catalog function and a carrier API adapter. Explain how you would grant least privilege, isolate service identities, rotate credentials, audit invocations and prevent unrestricted SQL access.

## Exercise 5 — Multi-agent versus single-agent design
Design a workflow with policy, order and response specialist agents. Compare it with a single agent that has the same tools. Identify where parallel execution is safe, how conflicting outputs are reconciled and how you prevent one specialist from inheriting another's excessive privileges.

## Exercise 6 — MCP interoperability
Explain how MCP could expose tools or resources to an agent. Define server trust, transport security, tool allow-listing, user authorization, schema validation, audit logging and human approval. Explain why MCP availability alone does not establish tool trustworthiness.

## Exercise 7 — Evaluation plan
Create at least 20 test cases spanning ordinary requests, ambiguous requests, missing data, conflicting policies, prompt injection, unauthorized tool calls and service failures. Score tool selection, task completion, evidence use, policy compliance, latency and cost.

## Exercise 8 — Human approval and consequential actions
Design a refund proposal workflow with an approval identity, amount limits, idempotency key, approval expiry, audit event and separate execution service. Demonstrate that the agent cannot directly execute the transaction.

## Exercise 9 — Production readiness
Define SLOs and incident procedures for tool availability, p95 latency, task success, unsafe action attempts, trace completeness, human escalation and cost per task. Include a kill switch and deterministic fallback.

## Suggested solutions and discussion points
- Prefer deterministic orchestration when the steps are known and stable.
- Keep model-generated tool proposals separate from tool execution; validate and authorize every invocation.
- The tool implementation, not the prompt, is the security boundary.
- Read-only access still requires user-level authorization and data minimisation.
- Require explicit approval for financial, legal, customer-impacting or otherwise consequential writes.
- Evaluate the complete agent system, including tools, policies, data and operational controls.
