# Databricks notebook source
# MAGIC %md
# MAGIC # Chapter 17.1 — Agent Architecture and Tool Calling
# MAGIC
# MAGIC Build a small, bounded GlobalMart support agent. The example uses deterministic routing to make tool boundaries visible before connecting an LLM.

# COMMAND ----------
from typing import Any, Dict, Callable
import json

# COMMAND ----------
# MAGIC %md
# MAGIC ## 1. Define a narrow business objective
# MAGIC
# MAGIC The agent may inspect an order and retrieve a policy excerpt. It may draft a response, but it cannot issue a refund or modify an order.

# COMMAND ----------
ORDERS = {
    "GM-1001": {"order_id": "GM-1001", "status": "DELIVERED", "promised_date": "2025-02-10", "delivered_date": "2025-02-12", "carrier_event": "Delivery completed two days after promise."},
    "GM-1002": {"order_id": "GM-1002", "status": "IN_TRANSIT", "promised_date": "2025-03-04", "delivered_date": None, "carrier_event": "Shipment departed regional facility."}
}
POLICY = "Delivery exceptions are reviewed by customer support. Compensation is not automatic. Verify carrier events before communicating a cause."

# COMMAND ----------
# MAGIC %md
# MAGIC ## 2. Implement tools with validation and least privilege

# COMMAND ----------
def get_order_summary(order_id: str) -> Dict[str, Any]:
    if not isinstance(order_id, str) or not order_id.strip():
        raise ValueError("order_id must be a non-empty string")
    order = ORDERS.get(order_id)
    if order is None:
        return {"found": False, "order_id": order_id}
    return {"found": True, **order}

def search_delivery_policy(query: str) -> Dict[str, str]:
    if not isinstance(query, str) or len(query) > 300:
        raise ValueError("query must be a string of at most 300 characters")
    return {"source_id": "POL-DELIVERY-01", "excerpt": POLICY}

TOOLS: Dict[str, Callable[..., Dict[str, Any]]] = {
    "get_order_summary": get_order_summary,
    "search_delivery_policy": search_delivery_policy,
}

# COMMAND ----------
# MAGIC %md
# MAGIC ## 3. Define a tool contract

# COMMAND ----------
tool_specs = [
    {"name": "get_order_summary", "description": "Retrieve a minimal summary for a known order ID.", "parameters": {"type": "object", "properties": {"order_id": {"type": "string"}}, "required": ["order_id"], "additionalProperties": False}},
    {"name": "search_delivery_policy", "description": "Retrieve the approved delivery policy excerpt.", "parameters": {"type": "object", "properties": {"query": {"type": "string"}}, "required": ["query"], "additionalProperties": False}}
]
print(json.dumps(tool_specs, indent=2))

# COMMAND ----------
# MAGIC %md
# MAGIC ## 4. Execute a bounded tool loop
# MAGIC
# MAGIC This transparent controller illustrates the execution contract. In an LLM-driven implementation, the model proposes a tool name and arguments; the application validates the proposal, executes only an allow-listed tool and returns the result to the model.

# COMMAND ----------
def execute_tool_call(name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
    if name not in TOOLS:
        raise PermissionError(f"Tool is not allow-listed: {name}")
    if not isinstance(arguments, dict):
        raise TypeError("Tool arguments must be a JSON object")
    return TOOLS[name](**arguments)

planned_calls = [
    ("get_order_summary", {"order_id": "GM-1001"}),
    ("search_delivery_policy", {"query": "late delivery review"}),
]
tool_results = []
for tool_name, arguments in planned_calls:
    tool_results.append({"tool": tool_name, "arguments": arguments, "result": execute_tool_call(tool_name, arguments)})
display(spark.createDataFrame([
    (item["tool"], json.dumps(item["arguments"]), json.dumps(item["result"])) for item in tool_results
], ["tool_name","arguments_json","result_json"]))

# COMMAND ----------
# MAGIC %md
# MAGIC ## 5. Compose a grounded draft

# COMMAND ----------
order_result = tool_results[0]["result"]
if not order_result["found"]:
    draft = "I could not locate the order. Please verify the order reference."
elif order_result["status"] == "DELIVERED":
    draft = f"Your order was delivered on {order_result['delivered_date']}, after the promised date of {order_result['promised_date']}. We are reviewing the delivery exception and available carrier events."
else:
    draft = f"Your order is currently {order_result['status']}. We will review the latest carrier events before confirming a delivery estimate."

agent_result = {
    "draft": draft,
    "sources": ["POL-DELIVERY-01"],
    "policy_caution": "Compensation is not automatic; no refund or adjustment has been initiated.",
    "requires_human_review": True
}
print(json.dumps(agent_result, indent=2))

# COMMAND ----------
# MAGIC %md
# MAGIC ## 6. Define stopping conditions and failure handling
# MAGIC - Maximum tool calls and maximum model turns.
# MAGIC - Tool allow-list and per-tool argument validation.
# MAGIC - Timeouts, bounded retries and idempotency for any write operation.
# MAGIC - Explicit handling for missing records, empty retrieval and conflicting evidence.
# MAGIC - Human approval for consequential actions.
# MAGIC - No recursive retries when a tool repeatedly fails.
# MAGIC
# MAGIC ## Key takeaways
# MAGIC An agent is a controlled loop around a model and tools. The tool implementation remains the security boundary; a prompt is not an authorization system.
