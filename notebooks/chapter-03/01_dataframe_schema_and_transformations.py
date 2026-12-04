# Databricks notebook source
# MAGIC %md
# MAGIC # Chapter 03 — PySpark Programming in Depth
# MAGIC
# MAGIC **Notebook 1: DataFrames, schemas, and transformations**  
# MAGIC **Scenario:** GlobalMart customer data

# COMMAND ----------

from pyspark.sql import functions as F
from pyspark.sql import types as T

# COMMAND ----------

# MAGIC %md
# MAGIC ## 1. Define an explicit schema
# MAGIC
# MAGIC Explicit schemas make expected data types clear and reduce ambiguity when ingesting structured data.

# COMMAND ----------

customer_schema = T.StructType([
    T.StructField("customer_id", T.LongType(), False),
    T.StructField("customer_name", T.StringType(), True),
    T.StructField("email", T.StringType(), True),
    T.StructField("city", T.StringType(), True),
    T.StructField("segment", T.StringType(), True),
    T.StructField("loyalty_points", T.IntegerType(), True),
])

customer_rows = [
    (1001, "Aarav Sen", "aarav@example.test", "Kolkata", "Gold", 820),
    (1002, "Mira Rao", "mira@example.test", "Hyderabad", "Silver", 420),
    (1003, "Kabir Das", None, "Kolkata", "Bronze", 90),
    (1004, "Anaya Iyer", "anaya@example.test", "Bengaluru", "Gold", 1250),
    (1005, "Ishaan Roy", "ishaan@example.test", None, "Silver", None),
]

customers = spark.createDataFrame(customer_rows, schema=customer_schema)
customers.printSchema()
display(customers)

# COMMAND ----------

# MAGIC %md
# MAGIC ## 2. Select, filter, and derive columns
# MAGIC
# MAGIC Use column expressions rather than Python row-by-row loops.

# COMMAND ----------

customer_view = (
    customers
    .select("customer_id", "customer_name", "city", "segment", "loyalty_points")
    .withColumn(
        "loyalty_tier",
        F.when(F.col("loyalty_points") >= 1000, "Platinum")
         .when(F.col("loyalty_points") >= 500, "Gold")
         .when(F.col("loyalty_points").isNotNull(), "Standard")
         .otherwise("Unclassified")
    )
    .filter(F.col("customer_id") >= 1001)
)

display(customer_view)

# COMMAND ----------

# MAGIC %md
# MAGIC ## 3. Clean and standardise values

# COMMAND ----------

clean_customers = (
    customers
    .withColumn("customer_name", F.trim(F.col("customer_name")))
    .withColumn("city", F.initcap(F.trim(F.col("city"))))
    .withColumn("email", F.lower(F.trim(F.col("email"))))
    .withColumn("city", F.coalesce(F.col("city"), F.lit("Unknown")))
    .withColumn("loyalty_points", F.coalesce(F.col("loyalty_points"), F.lit(0)))
)

display(clean_customers)

# COMMAND ----------

# MAGIC %md
# MAGIC ## 4. Data quality checks
# MAGIC
# MAGIC Treat quality checks as explicit pipeline steps. A null count is not the same as a complete validation framework.

# COMMAND ----------

quality_summary = clean_customers.agg(
    F.count("*").alias("row_count"),
    F.countDistinct("customer_id").alias("distinct_customer_ids"),
    F.sum(F.col("email").isNull().cast("int")).alias("missing_emails"),
    F.sum((F.col("city") == "Unknown").cast("int")).alias("unknown_cities")
)
display(quality_summary)

# COMMAND ----------

# MAGIC %md
# MAGIC ## 5. Group and aggregate

# COMMAND ----------

segment_summary = (
    clean_customers
    .groupBy("segment")
    .agg(
        F.count("*").alias("customers"),
        F.round(F.avg("loyalty_points"), 1).alias("average_points"),
        F.max("loyalty_points").alias("maximum_points")
    )
    .orderBy(F.desc("customers"))
)

display(segment_summary)

# COMMAND ----------

# MAGIC %md
# MAGIC ## 6. Inspect the plan

# COMMAND ----------

segment_summary.explain(mode="formatted")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Checkpoint
# MAGIC
# MAGIC You have created a DataFrame with an explicit schema, applied built-in transformations, handled missing values, and calculated quality and segment summaries.
