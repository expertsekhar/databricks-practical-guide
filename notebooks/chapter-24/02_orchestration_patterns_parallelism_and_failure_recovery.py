# Databricks notebook source
# MAGIC %md
# MAGIC # Chapter 24.2 — Orchestration Patterns, Parallelism and Failure Recovery
# MAGIC
# MAGIC Coordinate specialist agents while preserving predictable system behaviour.

# COMMAND ----------
# MAGIC %md
# MAGIC ## 1. Sequential orchestration
# MAGIC
# MAGIC Use sequential execution when one agent's output is required by the next. Example: inventory analysis informs a replenishment calculation, which is checked against policy.

# COMMAND ----------
def sequential_assessment(sku: str) -> dict:
    stock = dispatch_agent("inventory", sku=sku)
    if stock["status"] != "ok":
        return {"status": "incomplete", "reason": "Inventory evidence unavailable", "steps": [stock]}
    policy = dispatch_agent("policy")
    cover = stock["evidence"]["days_of_cover"]
    minimum = policy["evidence"]["minimum_cover_days"]
    decision = "review_replenishment" if cover < minimum else "monitor"
    return {
        "status": "completed",
        "decision": decision,
        "steps": [stock, policy],
        "policy_version": policy["evidence"]["policy_version"],
    }

print(sequential_assessment("P-102"))

# COMMAND ----------
# MAGIC %md
# MAGIC ## 2. Parallel specialist execution
# MAGIC
# MAGIC Independent research tasks can run concurrently. The deterministic simulation below uses a thread pool to illustrate fan-out/fan-in. In a production agent runtime, use the framework's supported async/task execution and cancellation primitives.

# COMMAND ----------
from concurrent.futures import ThreadPoolExecutor, as_completed
import time

def parallel_assessment(sku: str) -> list:
    tasks = {
        "inventory": lambda: dispatch_agent("inventory", sku=sku),
        "customer_impact": lambda: dispatch_agent("customer_impact", sku=sku),
        "policy": lambda: dispatch_agent("policy"),
    }
    outputs = {}
    with ThreadPoolExecutor(max_workers=3) as pool:
        futures = {pool.submit(fn): name for name, fn in tasks.items()}
        for future in as_completed(futures, timeout=15):
            name = futures[future]
            try:
                outputs[name] = future.result()
            except Exception as exc:
                outputs[name] = agent_result(name, "error", "Specialist failed", {"error_type": type(exc).__name__}, 0.0)
    return [outputs.get(name, agent_result(name, "timeout", "No response before deadline", {}, 0.0))
            for name in tasks]

parallel_results = parallel_assessment("P-102")
for item in parallel_results:
    print(item["agent"], item["status"])

# COMMAND ----------
# MAGIC %md
# MAGIC ## 3. Fan-out/fan-in synthesis
# MAGIC
# MAGIC The orchestrator should not blindly average confidence scores. It checks required evidence, handles conflicts, exposes missing results and avoids inventing a conclusion.

# COMMAND ----------
def synthesize(results: list) -> dict:
    by_agent = {r["agent"]: r for r in results}
    required = {"inventory", "customer_impact", "policy"}
    missing = required - set(by_agent)
    failed = [name for name in required if name in by_agent and by_agent[name]["status"] != "ok"]
    if missing or failed:
        return {
            "status": "partial",
            "missing_agents": sorted(missing),
            "failed_agents": sorted(failed),
            "conclusion": "Insufficient specialist evidence for a complete assessment.",
        }
    stock = by_agent["inventory"]["evidence"]
    customers = by_agent["customer_impact"]["evidence"]
    policy = by_agent["policy"]["evidence"]
    risk = stock["risk"]
    decision = "escalate_for_replenishment_review" if risk == "high" else "monitor"
    return {
        "status": "completed",
        "sku": stock["sku"],
        "stockout_risk": risk,
        "days_of_cover": stock["days_of_cover"],
        "open_orders": customers["open_orders"],
        "priority_customers": customers["priority_customers"],
        "policy_version": policy["policy_version"],
        "recommended_next_step": decision,
        "requires_human_review": True,
    }

assessment = synthesize(parallel_results)
print(assessment)

# COMMAND ----------
# MAGIC %md
# MAGIC ## 4. Timeouts, retries and idempotency
# MAGIC
# MAGIC Retry only transient failures, use bounded exponential backoff with jitter, and attach idempotency keys to side-effecting requests. A timeout does not prove that a remote operation failed; query its status before retrying a non-idempotent action.

# COMMAND ----------
def retryable_status(status: str) -> bool:
    return status in {"timeout", "temporarily_unavailable", "rate_limited"}

def retry_policy(attempt: int, base_seconds: float = 0.5, max_seconds: float = 8.0) -> float:
    if attempt < 1:
        raise ValueError("attempt must be >= 1")
    return min(max_seconds, base_seconds * (2 ** (attempt - 1)))

retry_plan = [(n, retry_policy(n)) for n in range(1, 5)]
display(spark.createDataFrame(retry_plan, ["attempt", "backoff_seconds"]))

# COMMAND ----------
# MAGIC %md
# MAGIC ## 5. Saga and compensation
# MAGIC
# MAGIC Distributed multi-agent workflows are not a single ACID transaction. If an orchestration performs multiple side effects, model the process as a saga with explicit forward actions, durable state and compensating actions. Prefer draft/prepare steps and a final commit after validation. Compensation is a business operation, not a database rollback.

# COMMAND ----------
saga = [
    ("reserve_inventory", "release_reservation"),
    ("create_purchase_draft", "cancel_purchase_draft"),
    ("request_manager_approval", "withdraw_pending_request"),
    ("submit_purchase_order", "supplier_cancellation_request"),
]
display(spark.createDataFrame(saga, ["forward_action", "compensating_action"]))

# COMMAND ----------
# MAGIC %md
# MAGIC ## 6. Shared context and state ownership
# MAGIC
# MAGIC Pass a compact task envelope with correlation ID, actor identity, tenant, deadline, allowed capabilities and required output schema. Avoid a writable shared memory blob. Each agent should own its internal state and return only task-relevant outputs. Use durable state for long-running work and make transitions idempotent.

# COMMAND ----------
task_context = {
    "correlation_id": "GM-MA-0001",
    "actor_id": "analyst-014",
    "tenant_id": "globalmart-retail",
    "deadline_seconds": 30,
    "allowed_agents": ["inventory", "customer_impact", "policy"],
    "data_classification": "internal",
    "side_effects_allowed": False,
}
print(task_context)

# COMMAND ----------
# MAGIC %md
# MAGIC ## Key takeaways
# MAGIC Parallelism is useful only for independent tasks. Sequential dependencies, bounded deadlines, typed partial results and explicit failure handling are essential. Treat distributed side effects as a saga with durable state and carefully designed compensations.
