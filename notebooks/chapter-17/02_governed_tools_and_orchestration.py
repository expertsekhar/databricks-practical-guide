# Databricks notebook source
# MAGIC %md
# MAGIC # Chapter 17.2 — Governed Enterprise Tools and Orchestration
# MAGIC
# MAGIC Design a secure tool layer for GlobalMart. The notebook separates tool contracts, identity, governance and orchestration from model reasoning.

# COMMAND ----------
from dataclasses import dataclass
from typing import List, Optional
import json

# COMMAND ----------
# MAGIC %md
# MAGIC ## 1. Classify tools by risk

# COMMAND ----------
@dataclass
class ToolContract:
    name: str
    purpose: str
    access: str
    risk: str
    approval_required: bool
    idempotency_required: bool

contracts = [
    ToolContract("lookup_order", "Read a minimal order summary", "read", "low", False, False),
    ToolContract("search_policy", "Retrieve approved policy text", "read", "low", False, False),
    ToolContract("prepare_refund_request", "Prepare a refund request without executing it", "write-proposal", "medium", True, True),
    ToolContract("issue_refund", "Execute a refund transaction", "write", "high", True, True),
]
display(spark.createDataFrame([c.__dict__ for c in contracts]))

# COMMAND ----------
# MAGIC %md
# MAGIC ## 2. Design a Unity Catalog function boundary
# MAGIC
# MAGIC A Unity Catalog function can expose a governed capability to authorized consumers. Keep function logic narrow, validate parameters, grant EXECUTE only to approved principals and avoid exposing unrestricted database access.

# COMMAND ----------
# MAGIC %python
# MAGIC # Illustrative SQL template — adapt catalog, schema, function body and grants.
# MAGIC # CREATE OR REPLACE FUNCTION main.globalmart.lookup_order_status(order_id STRING)
# MAGIC # RETURNS STRING
# MAGIC # LANGUAGE SQL
# MAGIC # RETURN (
# MAGIC #   SELECT status FROM main.globalmart.orders
# MAGIC #   WHERE order_id = lookup_order_status.order_id LIMIT 1
# MAGIC # );
# MAGIC #
# MAGIC # Grant EXECUTE to a dedicated group/service principal after security review:
# MAGIC # GRANT EXECUTE ON FUNCTION main.globalmart.lookup_order_status
# MAGIC # TO globalmart_support_agent;
# MAGIC # Validate function syntax and parameter qualification in your SQL runtime.
# MAGIC # Never grant broad catalog access merely to make an agent tool work.

# COMMAND ----------
# MAGIC %md
# MAGIC ## 3. Define an API tool adapter
# MAGIC
# MAGIC The adapter should authenticate with a managed identity or approved secret integration, apply a timeout and return a minimal response. This stub deliberately performs no network call.

# COMMAND ----------
def carrier_status_adapter(order_id: str, principal: str) -> dict:
    if principal not in {"support_agent_service"}:
        raise PermissionError("Caller is not authorized for carrier lookup")
    if not order_id.startswith("GM-"):
        raise ValueError("Invalid order reference format")
    return {"order_id": order_id, "carrier_status": "NOT_CONNECTED_IN_SAMPLE", "source": "carrier-api-adapter"}

print(carrier_status_adapter("GM-1001", "support_agent_service"))

# COMMAND ----------
# MAGIC %md
# MAGIC ## 4. Orchestrate a specialist workflow
# MAGIC
# MAGIC Prefer a deterministic workflow when the steps are known. Use multiple agents only when specialisation or independent context materially improves the task.

# COMMAND ----------
def policy_specialist(case: dict) -> dict:
    return {"policy_source": "POL-DELIVERY-01", "policy_summary": "Delivery exceptions are reviewed; compensation is not automatic."}

def order_specialist(case: dict) -> dict:
    return {"order_id": case["order_id"], "order_status": "DELIVERED", "verified_dates": {"promised": "2025-02-10", "actual": "2025-02-12"}}

def response_composer(policy: dict, order: dict) -> dict:
    return {"summary": f"Order {order['order_id']} was delivered after the promised date.", "sources": [policy["policy_source"]], "next_step": "Review carrier events and communicate verified facts.", "approval_required": True}

case = {"order_id": "GM-1001"}
workflow_result = response_composer(policy_specialist(case), order_specialist(case))
print(json.dumps(workflow_result, indent=2))

# COMMAND ----------
# MAGIC %md
# MAGIC ## 5. Human approval gate

# COMMAND ----------
def prepare_refund_proposal(order_id: str, reason: str, amount: float) -> dict:
    if amount <= 0:
        raise ValueError("Proposed amount must be positive")
    return {
        "proposal_id": f"PROPOSAL-{order_id}",
        "order_id": order_id,
        "reason": reason,
        "amount": amount,
        "status": "PENDING_HUMAN_APPROVAL",
        "execution_authorized": False
    }

proposal = prepare_refund_proposal("GM-1001", "Late delivery review", 10.0)
assert proposal["execution_authorized"] is False
print(json.dumps(proposal, indent=2))

# COMMAND ----------
# MAGIC %md
# MAGIC ## 6. MCP and external tool interoperability
# MAGIC
# MAGIC Model Context Protocol (MCP) can standardise how an AI application discovers and invokes external tools and resources. It does not automatically make a tool trustworthy. Apply server identity, transport security, tool allow-lists, argument validation, user authorization, audit logging and approval controls.
# MAGIC
# MAGIC ## Key takeaways
# MAGIC Enterprise agent design is primarily a governance and systems-engineering problem. Prefer narrow capabilities, deterministic orchestration where possible and explicit approval for writes.
