# Databricks notebook source
# MAGIC %md
# MAGIC # Chapter 23.1 — Agent Architecture, Tools and the Agent Loop
# MAGIC
# MAGIC Build a bounded GlobalMart agent that uses explicit business tools.

# COMMAND ----------
# MAGIC %md
# MAGIC ## 1. What makes an application an agent?
# MAGIC
# MAGIC A basic LLM call maps one prompt to one response. A RAG chain adds retrieval but may still follow a fixed sequence. An agent uses a model-driven or policy-driven loop to select tools, observe results and decide what to do next. The loop must have bounded steps, tool allowlists, authorization and safe stopping conditions.

# COMMAND ----------
# MAGIC %md
# MAGIC ## 2. Reference components
# MAGIC - Model: reasons over the request and available tool descriptions.
# MAGIC - Harness/agent loop: orchestrates decisions and tool execution.
# MAGIC - Tools: narrowly scoped functions, APIs, MCP servers or governed data services.
# MAGIC - State: current task/session state and optional durable memory.
# MAGIC - Agent server/runtime: exposes and hosts the application.
# MAGIC - Observability/evaluation: records tool calls, outcomes, quality, latency and cost.
# MAGIC - Governance: controls identities, permissions, data and actions.

# COMMAND ----------
# MAGIC %md
# MAGIC ## 3. Define GlobalMart's tool contracts
# MAGIC
# MAGIC Tools should be small, typed, documented and least-privileged. Read tools should be separated from state-changing tools. This example uses synthetic in-memory data and does not connect to inventory systems.

# COMMAND ----------
inventory = {
    "P-101": {"product": "4K television", "available_units": 18, "reorder_point": 10, "unit_cost": 420.0},
    "P-102": {"product": "front-load washing machine", "available_units": 4, "reorder_point": 8, "unit_cost": 310.0},
    "P-103": {"product": "air purifier", "available_units": 25, "reorder_point": 12, "unit_cost": 95.0},
}

def lookup_inventory(sku: str) -> dict:
    """Read current synthetic inventory for a known SKU."""
    if sku not in inventory:
        return {"status": "not_found", "sku": sku}
    return {"status": "ok", "sku": sku, **inventory[sku]}

def calculate_replenishment(sku: str, target_units: int = 20) -> dict:
    """Calculate a suggested order quantity; does not submit an order."""
    item = lookup_inventory(sku)
    if item["status"] != "ok":
        return item
    if target_units <= item["available_units"]:
        return {"status": "no_replenishment_needed", "sku": sku, "suggested_units": 0}
    quantity = target_units - item["available_units"]
    return {
        "status": "recommendation",
        "sku": sku,
        "suggested_units": quantity,
        "estimated_cost": round(quantity * item["unit_cost"], 2),
        "requires_human_approval": True,
    }

print(lookup_inventory("P-102"))
print(calculate_replenishment("P-102", target_units=20))

# COMMAND ----------
# MAGIC %md
# MAGIC ## 4. Create a tool registry
# MAGIC
# MAGIC Never expose arbitrary Python execution or unrestricted SQL as a general-purpose tool. Use explicit schemas and validate arguments at the tool boundary.

# COMMAND ----------
TOOLS = {
    "lookup_inventory": {
        "description": "Read inventory for one product SKU",
        "function": lookup_inventory,
        "required": ["sku"],
    },
    "calculate_replenishment": {
        "description": "Calculate a replenishment recommendation; does not place an order",
        "function": calculate_replenishment,
        "required": ["sku"],
    },
}

def invoke_tool(tool_name: str, arguments: dict) -> dict:
    if tool_name not in TOOLS:
        return {"status": "error", "message": "Tool is not allowlisted"}
    spec = TOOLS[tool_name]
    missing = [name for name in spec["required"] if name not in arguments]
    if missing:
        return {"status": "error", "message": f"Missing required arguments: {missing}"}
    if set(arguments) - {"sku", "target_units"}:
        return {"status": "error", "message": "Unexpected tool arguments"}
    return spec["function"](**arguments)

print(invoke_tool("lookup_inventory", {"sku": "P-102"}))
print(invoke_tool("delete_inventory", {"sku": "P-102"}))

# COMMAND ----------
# MAGIC %md
# MAGIC ## 5. A deterministic bounded agent loop
# MAGIC
# MAGIC In production, the model proposes a tool call through a supported tool-calling interface. The application validates the proposed tool and arguments, executes it, returns the observation to the model and repeats. This notebook uses a deterministic policy to make the control flow visible without invoking an LLM.

# COMMAND ----------
def globalmart_agent(question: str, max_steps: int = 3) -> dict:
    q = question.lower()
    if "p-102" not in q:
        return {"answer": "Please provide a supported product SKU.", "steps": []}
    steps = []
    observation = invoke_tool("lookup_inventory", {"sku": "P-102"})
    steps.append({"tool": "lookup_inventory", "observation": observation})
    if observation.get("status") != "ok":
        return {"answer": "I could not find that product.", "steps": steps}
    if "replenish" in q or "reorder" in q or "stock" in q:
        if len(steps) >= max_steps:
            return {"answer": "Stopped at the configured step limit.", "steps": steps}
        recommendation = invoke_tool(
            "calculate_replenishment", {"sku": "P-102", "target_units": 20}
        )
        steps.append({"tool": "calculate_replenishment", "observation": recommendation})
        answer = (
            f"Current stock is {observation['available_units']} units. "
            f"Suggested replenishment is {recommendation['suggested_units']} units. "
            "This is a recommendation only and requires human approval."
        )
        return {"answer": answer, "steps": steps}
    return {
        "answer": f"{observation['product']} has {observation['available_units']} units available.",
        "steps": steps,
    }

display(spark.createDataFrame([
    ("What is the stock for P-102?", globalmart_agent("What is the stock for P-102?")["answer"]),
    ("Should we reorder P-102?", globalmart_agent("Should we reorder P-102?")["answer"]),
], ["question", "agent_answer"]))

# COMMAND ----------
# MAGIC %md
# MAGIC ## 6. Agent loop safety controls
# MAGIC - Enforce a maximum number of steps and wall-clock budget.
# MAGIC - Allowlist tools and validate every argument.
# MAGIC - Authorize the caller independently of model reasoning.
# MAGIC - Apply idempotency keys to retried state-changing operations.
# MAGIC - Require approval for consequential actions.
# MAGIC - Return bounded, typed tool outputs; avoid leaking secrets or excess records.
# MAGIC - Record tool name, actor, redacted arguments, result status and latency.
# MAGIC
# MAGIC ## Key takeaways
# MAGIC The agent loop is an application control system. Model autonomy must remain inside deterministic boundaries established by identity, permissions, tool contracts, budgets and approval policies.
