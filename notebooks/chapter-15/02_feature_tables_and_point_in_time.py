# Databricks notebook source
# MAGIC %md
# MAGIC # Chapter 15.2 — Feature Tables and Point-in-Time Training
# MAGIC
# MAGIC Persist feature history and assemble training rows using only feature values available at each prediction timestamp. This is the central defence against temporal leakage.

# COMMAND ----------
from pyspark.sql import functions as F
from pyspark.sql import types as T

# COMMAND ----------
# MAGIC %md
# MAGIC ## 1. Create a small time-series feature history

# COMMAND ----------
feature_schema = T.StructType([
    T.StructField("customer_id", T.StringType(), False),
    T.StructField("feature_ts", T.TimestampType(), False),
    T.StructField("orders_90d", T.IntegerType(), False),
    T.StructField("spend_90d", T.DoubleType(), False),
])
feature_rows = [
    ("C001","2025-01-01 00:00:00",2,180.0),
    ("C001","2025-02-01 00:00:00",3,260.0),
    ("C001","2025-03-01 00:00:00",4,390.0),
    ("C002","2025-01-01 00:00:00",1,45.0),
    ("C002","2025-02-01 00:00:00",2,110.0),
]
feature_history = spark.createDataFrame(feature_rows, feature_schema).withColumn("feature_ts", F.to_timestamp("feature_ts"))
display(feature_history.orderBy("customer_id","feature_ts"))

# COMMAND ----------
# MAGIC %md
# MAGIC ## 2. Define prediction observations and labels
# MAGIC
# MAGIC The label indicates whether a customer placed an order during the 30 days *after* the prediction timestamp. Feature values must be selected from at or before that timestamp.

# COMMAND ----------
label_schema = T.StructType([
    T.StructField("customer_id", T.StringType(), False),
    T.StructField("prediction_ts", T.TimestampType(), False),
    T.StructField("repeat_order_30d", T.IntegerType(), False),
])
label_rows = [
    ("C001","2025-02-01 00:00:00",1),
    ("C002","2025-02-01 00:00:00",0),
]
observations = spark.createDataFrame(label_rows, label_schema).withColumn("prediction_ts", F.to_timestamp("prediction_ts"))

# COMMAND ----------
# MAGIC %md
# MAGIC ## 3. Perform an explicit point-in-time join
# MAGIC
# MAGIC For each observation, select the latest feature record whose timestamp is no later than the prediction timestamp.

# COMMAND ----------
from pyspark.sql.window import Window
candidate_features = (
    observations.alias("o")
    .join(
        feature_history.alias("f"),
        (F.col("o.customer_id") == F.col("f.customer_id")) &
        (F.col("f.feature_ts") <= F.col("o.prediction_ts")),
        "left"
    )
)
w = Window.partitionBy(F.col("o.customer_id"), F.col("o.prediction_ts")).orderBy(F.col("f.feature_ts").desc())
training_rows = (
    candidate_features
    .withColumn("feature_rank", F.row_number().over(w))
    .filter(F.col("feature_rank") == 1)
    .select(
        F.col("o.customer_id").alias("customer_id"),
        F.col("o.prediction_ts").alias("prediction_ts"),
        F.col("f.feature_ts").alias("selected_feature_ts"),
        F.col("f.orders_90d").alias("orders_90d"),
        F.col("f.spend_90d").alias("spend_90d"),
        F.col("o.repeat_order_30d").alias("label"),
    )
)
display(training_rows)

# COMMAND ----------
# MAGIC %md
# MAGIC ## 4. Assert temporal correctness

# COMMAND ----------
future_feature_violations = training_rows.filter(
    F.col("selected_feature_ts").isNotNull() &
    (F.col("selected_feature_ts") > F.col("prediction_ts"))
).count()
assert future_feature_violations == 0, "Future feature data leaked into training rows"

# COMMAND ----------
# MAGIC %md
# MAGIC ## 5. Unity Catalog Feature Engineering API pattern
# MAGIC
# MAGIC The following is a deployment pattern, not a guaranteed drop-in cell for every workspace. Confirm the installed Feature Engineering client version and current API signature. The table must be registered with valid primary keys and, for time-series lookups, a timestamp key.

# COMMAND ----------
# MAGIC %python
# MAGIC # Example API pattern — enable only after validating the workspace/runtime:
# MAGIC # from databricks.feature_engineering import FeatureEngineeringClient, FeatureLookup
# MAGIC # fe = FeatureEngineeringClient()
# MAGIC # fe.create_table(
# MAGIC #     name="main.globalmart.gm_ch15_customer_feature_history",
# MAGIC #     primary_keys=["customer_id"],
# MAGIC #     df=feature_history,
# MAGIC #     description="GlobalMart customer activity features"
# MAGIC # )
# MAGIC #
# MAGIC # A time-series feature table requires the appropriate timestamp-key
# MAGIC # declaration supported by your client version. Then create a training
# MAGIC # set with a FeatureLookup that supplies lookup_key and timestamp_lookup_key.
# MAGIC # Consult the installed SDK reference before uncommenting; do not omit
# MAGIC # timestamp semantics for historical observations.

# COMMAND ----------
# MAGIC %md
# MAGIC ## 6. Prevent leakage beyond the join
# MAGIC - Define the prediction timestamp before deriving features.
# MAGIC - Exclude post-outcome fields and post-prediction events.
# MAGIC - Fit imputers, encoders and scalers on training data only.
# MAGIC - Split data chronologically when the business problem is temporal.
# MAGIC - Retain source snapshots, feature-definition version and label window.
# MAGIC
# MAGIC ## Key takeaways
# MAGIC Point-in-time correctness is a data-model and governance requirement. A feature store can help manage lookups, but it cannot repair an incorrectly defined label, timestamp or leakage-prone transformation.
