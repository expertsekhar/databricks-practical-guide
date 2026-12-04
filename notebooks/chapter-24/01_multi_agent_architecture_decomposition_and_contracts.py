# Databricks notebook source
# MAGIC %md
# MAGIC # Chapter 24.1 — Multi-Agent Architecture, Decomposition and Contracts
# MAGIC
# MAGIC Decompose GlobalMart's cross-functional task into bounded specialist agents.

# COMMAND ----------
# MAGIC %md
# MAGIC ## 1. Why multiple agents?
# MAGIC
# MAGIC A multi-agent system contains two or more independently scoped agents coordinated to complete a task. Specialization can improve focus, ownership and independent evaluation. It also introduces communication overhead, latency, duplicated context, inconsistent outputs and a larger security boundary.

# COMMAND ----------
# MAGIC %md
# MAGIC ## 2. GlobalMart business request
# MAGIC
# MAGIC "Assess stockout risk for P-102, estimate customer impact, check the replenishment policy and prepare an action brief."
# MAGIC
# MAGIC Specialist responsibilities:
# MAGIC - Inventory agent: stock position and supply risk.
# MAGIC - Customer-impact agent: synthetic demand and customer exposure.
# MAGIC - Policy agent: approved replenishment rules.
# MAGIC - Analytics agent: synthesize quantitative evidence and uncertainty.
# MAGIC - Orchestrator: delegate, validate, reconcile and report.

# COMMAND ----------
inventory_data = {
    "P-101": {"on_hand": 18, "daily_demand": 2.0, "lead_time_days": 5},
    "P-102": {"on_hand": 4, "daily_demand": 3.0, "lead_time_days": 7},
    "P-103": {"on_hand": 25, "daily_demand": 1.5, "lead_time_days": 4},
}
customer_data = {
    "P-101": {"open_orders": 5, "priority_customers": 1},
    "P-102": {"open_orders": 19, "priority_customers": 6},
    "P-103": {"open_orders": 2, "priority_customers": 0},
}
policy_data = {
    "minimum_cover_days": 5,
    "approval_required_above_units": 10,
    "policy_version": "GM-SUPPLY-004-v3",
}

# COMMAND ----------
# MAGIC %md
# MAGIC ## 3. Define a common agent response contract
# MAGIC
# MAGIC Every specialist returns the same envelope. The orchestrator should reject malformed results and preserve provenance and limitations.

# COMMAND ----------
def agent_result(agent: str, status: str, summary: str, evidence: dict,
                 confidence: float, limitations: list | None = None) -> dict:
    if not 0.0 <= confidence <= 1.0:
        raise ValueError("confidence must be between 0 and 1")
    return {
        "agent": agent,
        "status": status,
        "summary": summary,
        "evidence": evidence,
        "confidence": confidence,
        "limitations": limitations or [],
    }

def inventory_agent(sku: str) -> dict:
    row = inventory_data.get(sku)
    if row is None:
        return agent_result("inventory", "not_found", "SKU not found", {}, 0.0)
    cover = row["on_hand"] / row["daily_demand"]
    risk = "high" if cover < row["lead_time_days"] else "low"
    return agent_result(
        "inventory", "ok", f"{risk.title()} stockout risk",
        {"sku": sku, **row, "days_of_cover": round(cover, 2), "risk": risk},
        0.98, ["Synthetic stock and demand data"]
    )

def customer_impact_agent(sku: str) -> dict:
    row = customer_data.get(sku)
    if row is None:
        return agent_result("customer_impact", "not_found", "No customer data", {}, 0.0)
    return agent_result(
        "customer_impact", "ok",
        f"{row['open_orders']} open orders may be exposed",
        {"sku": sku, **row}, 0.90, ["Synthetic order and customer data"]
    )

def policy_agent() -> dict:
    return agent_result(
        "policy", "ok", "Replenishment policy retrieved",
        policy_data, 0.99, ["Illustrative policy snapshot; verify current approved policy"]
    )

print(inventory_agent("P-102"))
print(customer_impact_agent("P-102"))
print(policy_agent())

# COMMAND ----------
# MAGIC %md
# MAGIC ## 4. Agent registry and responsibility boundaries
# MAGIC
# MAGIC The registry is an application-level allowlist. Do not let a model invent arbitrary agent names, endpoints or credentials.

# COMMAND ----------
AGENTS = {
    "inventory": {"description": "Read stock and supply risk", "callable": inventory_agent},
    "customer_impact": {"description": "Estimate customer exposure", "callable": customer_impact_agent},
    "policy": {"description": "Retrieve approved replenishment policy", "callable": lambda: policy_agent()},
}

def dispatch_agent(agent_name: str, **kwargs) -> dict:
    if agent_name not in AGENTS:
        return agent_result("orchestrator", "denied", "Agent is not registered", {}, 1.0)
    return AGENTS[agent_name]["callable"](**kwargs)

print(dispatch_agent("inventory", sku="P-102")["summary"])
print(dispatch_agent("unregistered_agent", sku="P-102")["status"])

# COMMAND ----------
# MAGIC %md
# MAGIC ## 5. Orchestration boundary
# MAGIC
# MAGIC The orchestrator owns task decomposition and synthesis; specialists own their domain logic. Avoid circular delegation. A specialist should not silently become a second orchestrator unless a hierarchy is explicitly designed and bounded.

# COMMAND ----------
request = {
    "task_id": "GM-MA-0001",
    "sku": "P-102",
    "question": "Assess stockout risk, customer impact and replenishment policy",
    "actor_id": "analyst-014",
    "allowed_agents": ["inventory", "customer_impact", "policy"],
}
results = [
    dispatch_agent("inventory", sku=request["sku"]),
    dispatch_agent("customer_impact", sku=request["sku"]),
    dispatch_agent("policy"),
]
for result in results:
    print(result["agent"], result["status"], result["summary"])

# COMMAND ----------
# MAGIC %md
# MAGIC ## 6. When to use each architecture
# MAGIC - Single agent: small toolset and one coherent reasoning domain.
# MAGIC - Sequential agents: downstream work depends on upstream outputs.
# MAGIC - Parallel specialists: independent research can run concurrently.
# MAGIC - Supervisor/router: requests need dynamic domain selection.
# MAGIC - Hierarchical: complex domains need bounded sub-orchestration.
# MAGIC - Deterministic workflow: fixed sequence, strict timing or transactional guarantees.
# MAGIC
# MAGIC ## Key takeaways
# MAGIC Good multi-agent design begins with decomposition and contracts, not with the number of agents. Each agent needs a distinct responsibility, constrained capabilities and a testable output contract.
