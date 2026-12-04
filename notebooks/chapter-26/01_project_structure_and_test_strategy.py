# Databricks notebook source
# MAGIC %md
# MAGIC # Chapter 26.1 — Project Structure and Test Strategy
# MAGIC
# MAGIC Treat production Databricks projects as software products: source-controlled,
# MAGIC testable, reviewable and reproducibly deployable.

# COMMAND ----------
# MAGIC %md
# MAGIC ## 1. Engineering principles
# MAGIC - Keep transformation logic in importable Python modules where practical.
# MAGIC - Keep notebooks thin: parameterise, call reusable code and display results.
# MAGIC - Keep environment configuration outside business logic.
# MAGIC - Test deterministic functions without requiring a Databricks workspace.
# MAGIC - Test Spark transformations with representative schemas and edge cases.
# MAGIC - Keep workspace integration tests separate from portable unit tests.

# COMMAND ----------
from decimal import Decimal
from typing import Mapping, Any

def normalise_order_record(record: Mapping[str, Any]) -> dict:
    """Validate and normalise a single GlobalMart order record."""
    required = {"order_id", "customer_id", "order_total", "status"}
    missing = required.difference(record.keys())
    if missing:
        raise ValueError(f"Missing required fields: {sorted(missing)}")
    order_id = int(record["order_id"])
    customer_id = int(record["customer_id"])
    amount = Decimal(str(record["order_total"]))
    status = str(record["status"]).strip().upper()
    if order_id <= 0 or customer_id <= 0:
        raise ValueError("Identifiers must be positive")
    if amount < 0:
        raise ValueError("Order total cannot be negative")
    if status not in {"NEW", "PAID", "SHIPPED", "CANCELLED", "RETURNED"}:
        raise ValueError(f"Unsupported order status: {status}")
    return {
        "order_id": order_id,
        "customer_id": customer_id,
        "order_total": amount.quantize(Decimal("0.01")),
        "status": status,
    }

# COMMAND ----------
# MAGIC %md
# MAGIC ## 2. Portable unit-test examples
# MAGIC Move these checks into tests/unit/test_quality.py and run with pytest in CI.

# COMMAND ----------
valid = {
    "order_id": "7001", "customer_id": "1001",
    "order_total": "1250.5", "status": " paid ",
}
normalised = normalise_order_record(valid)
assert normalised["order_id"] == 7001
assert normalised["order_total"] == Decimal("1250.50")
assert normalised["status"] == "PAID"

def expect_value_error(payload, expected_fragment):
    try:
        normalise_order_record(payload)
    except ValueError as exc:
        assert expected_fragment in str(exc)
        return
    raise AssertionError("Expected ValueError was not raised")

expect_value_error(
    {"customer_id": 1001, "order_total": 10, "status": "NEW"},
    "Missing required fields",
)
expect_value_error(
    {"order_id": 1, "customer_id": 2, "order_total": -1, "status": "NEW"},
    "cannot be negative",
)
expect_value_error(
    {"order_id": 1, "customer_id": 2, "order_total": 10, "status": "UNKNOWN"},
    "Unsupported order status",
)
print("Portable order-normalisation checks passed.")

# COMMAND ----------
# MAGIC %md
# MAGIC ## 3. Spark transformation with explicit schema
# MAGIC Use explicit types at ingestion boundaries, especially for identifiers,
# MAGIC timestamps and money. Do not infer production schemas from small samples.

# COMMAND ----------
from pyspark.sql import functions as F
from pyspark.sql import types as T

schema = T.StructType([
    T.StructField("order_id", T.LongType(), False),
    T.StructField("customer_id", T.LongType(), False),
    T.StructField("order_total", T.DecimalType(12, 2), True),
    T.StructField("status", T.StringType(), True),
    T.StructField("order_ts_text", T.StringType(), True),
])
orders = spark.createDataFrame([
    (7001, 1001, Decimal("1250.50"), "PAID", "2026-11-01 10:00:00"),
    (7002, 1002, Decimal("750.00"), "NEW", "2026-11-01 10:15:00"),
    (7003, 1001, Decimal("-10.00"), "PAID", "2026-11-01 10:30:00"),
    (7004, 1003, Decimal("0.00"), "UNKNOWN", "2026-11-01 10:45:00"),
], schema=schema).withColumn("order_ts", F.to_timestamp("order_ts_text")).drop("order_ts_text")

# COMMAND ----------
# MAGIC %md
# MAGIC ## 4. Accepted and rejected records
# MAGIC Preserve rejected rows with a reason; do not silently discard failures.

# COMMAND ----------
classified = orders.withColumn(
    "rejection_reason",
    F.when(F.col("order_id").isNull(), "MISSING_ORDER_ID")
     .when(F.col("customer_id").isNull(), "MISSING_CUSTOMER_ID")
     .when(F.col("order_total").isNull(), "MISSING_ORDER_TOTAL")
     .when(F.col("order_total") < 0, "NEGATIVE_ORDER_TOTAL")
     .when(~F.upper(F.trim(F.col("status"))).isin(
         "NEW", "PAID", "SHIPPED", "CANCELLED", "RETURNED"
     ), "INVALID_STATUS")
)
accepted = classified.filter(F.col("rejection_reason").isNull())
rejected = classified.filter(F.col("rejection_reason").isNotNull())
display(accepted)
display(rejected)

# COMMAND ----------
# MAGIC %md
# MAGIC ## 5. Quality gates
# MAGIC Thresholds are business decisions and must be approved by data owners.

# COMMAND ----------
total_count = classified.count()
rejected_count = rejected.count()
rejection_rate = rejected_count / total_count if total_count else 0.0
assert total_count > 0, "Input dataset is empty"
assert rejection_rate <= 0.50, (
    f"Rejected record rate {rejection_rate:.1%} exceeds example threshold"
)
print({
    "input_rows": total_count,
    "accepted_rows": accepted.count(),
    "rejected_rows": rejected_count,
    "rejection_rate": round(rejection_rate, 4),
})

# COMMAND ----------
# MAGIC %md
# MAGIC ## 6. Test portfolio and production checklist
# MAGIC
# MAGIC ```text
# MAGIC tests/
# MAGIC ├── unit/test_quality.py
# MAGIC ├── spark/test_order_transform.py
# MAGIC └── integration/
# MAGIC     ├── test_catalog_permissions.py
# MAGIC     └── test_job_contract.py
# MAGIC ```
# MAGIC
# MAGIC - [ ] Business rules are reusable, typed and independently testable.
# MAGIC - [ ] Tests cover nulls, duplicates, invalid values and boundary conditions.
# MAGIC - [ ] Data contracts and quality thresholds have named owners.
# MAGIC - [ ] No credentials or production data are committed.
# MAGIC - [ ] Logs include run identifiers and actionable failure context.
# MAGIC - [ ] Integration tests use isolated schemas and non-production data.
