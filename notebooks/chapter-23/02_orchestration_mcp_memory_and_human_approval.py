# Databricks notebook source
# MAGIC %md
# MAGIC # Chapter 23.2 — Orchestration, MCP, Memory and Human Approval
# MAGIC
# MAGIC Coordinate tools and multi-step workflows without losing control.

# COMMAND ----------
# MAGIC %md
# MAGIC ## 1. Plan-act-observe workflow
# MAGIC
# MAGIC A multi-step agent may classify intent, retrieve evidence, inspect operational data, calculate a recommendation and prepare a business action. Keep the plan inspectable and make each step independently authorized.

# COMMAND ----------
workflow = [
    (1, "Understand request", "Classify user intent and required permissions"),
    (2, "Retrieve policy", "Find current approved replenishment policy"),
    (3, "Inspect inventory", "Read the requested SKU and stock position"),
    (4, "Calculate proposal", "Compute suggested quantity and estimated value"),
    (5, "Prepare request", "Create a draft request with idempotency key"),
    (6, "Human approval", "Authorized manager approves or rejects"),
    (7, "Execute approved action", "Downstream system validates approval and commits"),
    (8, "Audit outcome", "Record actor, decision, action and transaction reference"),
]
display(spark.createDataFrame(workflow, ["step", "activity", "control"]))

# COMMAND ----------
# MAGIC %md
# MAGIC ## 2. Tool integration patterns
# MAGIC
# MAGIC - Python tools: application-local functions with typed inputs and outputs.
# MAGIC - Unity Catalog functions: governed SQL/Python functions with explicit privileges.
# MAGIC - MCP servers: standard protocol for discovering and invoking tools/resources.
# MAGIC - Genie agents: natural-language access to governed structured data where supported.
# MAGIC - External APIs: enterprise services protected by service identity, network controls and scoped permissions.
# MAGIC
# MAGIC Tool descriptions are not security controls. The server and target system must independently authorize each operation.

# COMMAND ----------
# MAGIC %md
# MAGIC ## 3. MCP conceptual contract
# MAGIC
# MAGIC MCP standardizes how an agent discovers and invokes tools and accesses resources. A client connects to an MCP server, discovers its exposed capabilities and invokes a named tool with structured arguments. Validate server identity, transport, authentication, scopes and tool schemas. Avoid treating arbitrary third-party MCP servers as trusted.

# COMMAND ----------
mcp_tool_catalog = [
    ("inventory.read","Read inventory for a SKU","read:inventory","No"),
    ("policy.search","Search approved policy documents","read:policy","No"),
    ("purchase_request.prepare","Prepare a draft purchase request","write:purchase-draft","Yes, policy approval before final submission"),
]
display(spark.createDataFrame(
    mcp_tool_catalog,
    ["tool_name", "description", "required_scope", "human_approval"]
))

# COMMAND ----------
# MAGIC %md
# MAGIC ## 4. Session state versus durable memory
# MAGIC
# MAGIC Session state belongs to an active conversation or task: transcript, current plan, tool results and pending approval. Long-term memory stores selected facts or preferences that should be recalled across sessions. Do not persist sensitive information merely because it appeared in a conversation. Apply actor/tenant partitioning, retention, deletion and review policies.

# COMMAND ----------
session_state = {
    "session_id": "GM-SESSION-001",
    "actor_id": "employee-123",
    "task": "replenishment review for P-102",
    "plan_step": 4,
    "pending_approval": True,
    "draft_request_id": "PR-DRAFT-0007",
}
print(session_state)

# COMMAND ----------
# MAGIC %md
# MAGIC ## 5. Human approval gate
# MAGIC
# MAGIC The model can prepare a proposal, but the business application must require a real authenticated approval from an authorized approver. Never accept a model-generated string such as approved=true as proof of approval.

# COMMAND ----------
def prepare_purchase_request(sku: str, quantity: int, actor_id: str) -> dict:
    if quantity <= 0:
        return {"status": "rejected", "reason": "Quantity must be positive"}
    return {
        "status": "draft",
        "request_id": "PR-DRAFT-0007",
        "sku": sku,
        "quantity": quantity,
        "created_by": actor_id,
        "approval_required": True,
        "submitted_to_supplier": False,
    }

draft = prepare_purchase_request("P-102", 16, "employee-123")
print(draft)

# COMMAND ----------
# MAGIC %md
# MAGIC ## 6. Approval and execution boundaries
# MAGIC
# MAGIC In production, approval is performed in a workflow or procurement application. The approver identity, role, decision, timestamp and request version are verified server-side. Only after approval should a separately authorized service submit the order. This example intentionally does not implement a supplier submission function.

# COMMAND ----------
def validate_approval(approval_record: dict, request_id: str) -> bool:
    required = {"request_id", "approver_id", "decision", "role", "approval_reference"}
    if not required.issubset(approval_record):
        return False
    return (
        approval_record["request_id"] == request_id
        and approval_record["decision"] == "approved"
        and approval_record["role"] in {"procurement_manager", "finance_approver"}
        and bool(approval_record["approval_reference"])
    )

sample_approval = {
    "request_id": "PR-DRAFT-0007",
    "approver_id": "manager-009",
    "decision": "approved",
    "role": "procurement_manager",
    "approval_reference": "WF-APPROVAL-8821",
}
print(validate_approval(sample_approval, draft["request_id"]))

# COMMAND ----------
# MAGIC %md
# MAGIC ## 7. Databricks Agent Bricks project lifecycle
# MAGIC
# MAGIC Agent Bricks is the current Databricks agent developer platform. The CLI can scaffold framework-based projects, run local development, declare managed resources in agent.toml, and deploy to Agent Runtime. Current CLI documentation marks the CLI experimental, so pin versions and validate before adopting it for production.

# COMMAND ----------
# MAGIC %bash
# MAGIC # Illustrative commands from current Agent Bricks CLI guidance:
# MAGIC # pip install databricks-agentbricks
# MAGIC # databricks auth login --host https://<workspace-host> --profile <profile>
# MAGIC # agentbricks login --profile <profile>
# MAGIC # agentbricks init globalmart-agent --framework langgraph
# MAGIC # cd globalmart-agent
# MAGIC # agentbricks dev
# MAGIC # agentbricks deploy globalmart-agent
# MAGIC #
# MAGIC # Add only approved tools and bind memory/session stores as required.
# MAGIC # Review agent.toml and generated permissions before deployment.

# COMMAND ----------
# MAGIC %md
# MAGIC ## Key takeaways
# MAGIC MCP and other tool interfaces improve interoperability, but they do not replace authorization. Separate session state from durable memory, and keep human approval and final execution in trusted business systems.
