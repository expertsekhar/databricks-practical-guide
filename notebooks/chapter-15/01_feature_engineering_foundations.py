# Databricks notebook source
# MAGIC %md
# MAGIC # Chapter 15.1 — Feature Engineering Foundations
# MAGIC
# MAGIC Build reusable GlobalMart customer features from order-level data. The notebook focuses on deterministic transformations, keys, feature definitions and data quality.

# COMMAND ----------
from pyspark.sql import functions as F
from pyspark.sql import types as T

# COMMAND ----------
# Configure these values for your workspace.
CATALOG = "main"
SCHEMA = "globalmart"
ORDERS_TABLE = f"{CATALOG}.{SCHEMA}.orders"

# COMMAND ----------
# MAGIC %md
# MAGIC ## 1. Create a reproducible sample when the chapter dataset is unavailable
# MAGIC
# MAGIC In a real project, replace this block with the governed Silver orders table. Timestamps are UTC in this example.

# COMMAND ----------
sample_schema = T.StructType([
    T.StructField("order_id", T.StringType(), False),
    T.StructField("customer_id", T.StringType(), False),
    T.StructField("order_ts", T.StringType(), False),
    T.StructField("order_amount", T.StringType(), False),
    T.StructField("order_status", T.StringType(), False),
])
sample_rows = [
    ("O1001","C001","2025-01-03 10:00:00","125.50","COMPLETED"),
    ("O1002","C001","2025-01-17 12:00:00","80.00","COMPLETED"),
    ("O1003","C001","2025-02-02 09:30:00","210.00","COMPLETED"),
    ("O1004","C002","2025-01-09 14:00:00","45.00","COMPLETED"),
    ("O1005","C002","2025-02-11 16:00:00","65.00","COMPLETED"),
    ("O1006","C003","2025-02-15 11:00:00","340.00","CANCELLED"),
]
orders = spark.createDataFrame(sample_rows, sample_schema)
orders = (orders\n    .withColumn("order_ts", F.to_timestamp("order_ts"))\n    .withColumn("order_amount", F.col("order_amount").cast("decimal(12,2)"))\n)
display(orders)

# COMMAND ----------
# MAGIC %md
# MAGIC ## 2. Define an observation timestamp
# MAGIC
# MAGIC Features must be computed only from events available at the prediction point. A fixed timestamp makes this example repeatable.

# COMMAND ----------
observation_ts = F.to_timestamp(F.lit("2025-03-01 00:00:00"))
eligible_orders = (
    orders
    .filter(F.col("order_status") == "COMPLETED")
    .filter(F.col("order_ts") < observation_ts)
)

# COMMAND ----------
# MAGIC %md
# MAGIC ## 3. Engineer customer-level features

# COMMAND ----------
customer_features = (
    eligible_orders
    .groupBy("customer_id")
    .agg(
        F.countDistinct("order_id").alias("orders_365d"),
        F.sum("order_amount").cast("decimal(18,2)").alias("lifetime_spend"),
        F.avg("order_amount").cast("decimal(18,2)").alias("average_basket_value"),
        F.max("order_ts").alias("last_order_ts"),
    )
    .withColumn("feature_as_of_ts", observation_ts)
    .withColumn(
        "days_since_last_order",
        F.datediff(F.to_date("feature_as_of_ts"), F.to_date("last_order_ts"))
    )
)
display(customer_features.orderBy("customer_id"))

# COMMAND ----------
# MAGIC %md
# MAGIC ## 4. Validate feature contracts
# MAGIC
# MAGIC A feature contract documents its meaning, type, key, calculation window, owner and freshness expectation. These checks catch invalid values before publication.

# COMMAND ----------
feature_quality = customer_features.select(
    F.count("*").alias("row_count"),
    F.sum(F.when(F.col("customer_id").isNull(), 1).otherwise(0)).alias("null_keys"),
    F.sum(F.when(F.col("orders_365d") < 0, 1).otherwise(0)).alias("negative_order_counts"),
    F.sum(F.when(F.col("lifetime_spend") < 0, 1).otherwise(0)).alias("negative_spend"),
    F.sum(F.when(F.col("days_since_last_order") < 0, 1).otherwise(0)).alias("future_last_orders"),
)
display(feature_quality)

# COMMAND ----------
# MAGIC %md
# MAGIC ## 5. Publish a Delta feature dataset
# MAGIC
# MAGIC This Delta table is the offline feature dataset. In a governed deployment, publish it in Unity Catalog and grant consumers least-privilege access.

# COMMAND ----------
FEATURE_TABLE = f"{CATALOG}.{SCHEMA}.gm_ch15_customer_features"
# Uncomment after confirming catalog/schema, ownership and write privileges.
# (customer_features.write
#     .format("delta")
#     .mode("overwrite")
#     .option("overwriteSchema", "true")
#     .saveAsTable(FEATURE_TABLE))

# COMMAND ----------
# MAGIC %md
# MAGIC ## 6. Feature definition register
# MAGIC
# MAGIC Keep business definitions alongside implementation. A production feature platform should version definitions and review breaking changes.

# COMMAND ----------
feature_register = [
    ("orders_365d", "Distinct completed orders in the lookback window", "customer_id", "daily", "Customer Analytics"),
    ("lifetime_spend", "Sum of completed order amount available as of observation time", "customer_id", "daily", "Customer Analytics"),
    ("average_basket_value", "Average completed order amount", "customer_id", "daily", "Customer Analytics"),
    ("days_since_last_order", "Calendar days between observation and last completed order", "customer_id", "daily", "Customer Analytics"),
]
display(spark.createDataFrame(feature_register, ["feature_name","definition","primary_key","refresh_cadence","owner"]))

# COMMAND ----------
# MAGIC %md
# MAGIC ## Key takeaways
# MAGIC - Features are versioned data products, not just columns in a notebook.
# MAGIC - Keys, time semantics, ownership, refresh cadence and quality rules are part of the feature contract.
# MAGIC - Keep the offline feature source governed and reproducible; never silently overwrite historical training inputs.
