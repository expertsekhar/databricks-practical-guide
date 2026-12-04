# Databricks notebook source
# MAGIC %md
# MAGIC # Chapter 03 — UDFs and Performance Patterns
# MAGIC
# MAGIC **Notebook 3: Choosing efficient PySpark expressions**
# MAGIC
# MAGIC This notebook compares equivalent native Spark expressions and a Python UDF. It demonstrates plan inspection; timings are deliberately not treated as a universal benchmark.

# COMMAND ----------

from pyspark.sql import functions as F
from pyspark.sql import types as T

# COMMAND ----------

products = spark.createDataFrame([
    (1, "  wireless mouse  ", 799.0),
    (2, "USB-C HUB", 1499.0),
    (3, "laptop stand", 1199.0),
    (4, None, 499.0),
], ["product_id", "product_name", "price"])

# COMMAND ----------

# MAGIC %md
# MAGIC ## 1. Prefer built-in functions when possible
# MAGIC
# MAGIC Normalise product names using Spark SQL expressions.

# COMMAND ----------

native_result = products.withColumn(
    "normalised_name",
    F.when(F.col("product_name").isNull(), F.lit("unknown"))
     .otherwise(F.lower(F.trim(F.col("product_name"))))
)
display(native_result)
native_result.explain(mode="formatted")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 2. Python UDF example
# MAGIC
# MAGIC A Python UDF can be useful for logic that cannot reasonably be expressed with built-in functions. It introduces Python execution overhead and may limit some optimisations. Consider Pandas UDFs or other alternatives for suitable workloads, but validate compatibility and performance.

# COMMAND ----------

@F.udf(returnType=T.StringType())
def normalise_product_name(value):
    if value is None:
        return "unknown"
    return value.strip().lower()

udf_result = products.withColumn(
    "normalised_name",
    normalise_product_name(F.col("product_name"))
)
display(udf_result)
udf_result.explain(mode="formatted")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 3. Avoid collecting unbounded data
# MAGIC
# MAGIC Use limit before collect when you need a small sample on the driver. For distributed processing, keep operations in DataFrames.

# COMMAND ----------

sample_rows = products.orderBy("product_id").limit(3).collect()
for row in sample_rows:
    print(row)

# COMMAND ----------

# MAGIC %md
# MAGIC ## 4. Filter early and project only needed columns
# MAGIC
# MAGIC Catalyst can optimise many expressions, but clear projections and filters also make intent easier to understand.

# COMMAND ----------

high_value_products = (
    products
    .filter(F.col("price") >= 700)
    .select("product_id", "product_name", "price")
)
display(high_value_products)
high_value_products.explain(mode="formatted")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 5. Cache only when reuse justifies it
# MAGIC
# MAGIC Caching consumes cluster memory and can add overhead. Persist only a DataFrame that is reused enough to justify the cost, and release it when finished.

# COMMAND ----------

reusable = products.filter(F.col("price") >= 700).cache()
try:
    print("Rows:", reusable.count())
    display(reusable.groupBy().agg(F.round(F.avg("price"), 2).alias("average_price")))
finally:
    reusable.unpersist()

# COMMAND ----------

# MAGIC %md
# MAGIC ## 6. Practical checklist
# MAGIC
# MAGIC - Prefer native DataFrame and SQL functions where possible.
# MAGIC - Select only columns required by downstream operations.
# MAGIC - Filter early when it reduces data meaningfully.
# MAGIC - Check join keys, nulls, duplicate keys, and output cardinality.
# MAGIC - Inspect physical plans and Spark UI metrics.
# MAGIC - Avoid large `collect()` and `toPandas()` calls.
# MAGIC - Cache only for demonstrated reuse; unpersist when finished.
# MAGIC - Benchmark with representative data and repeatable conditions.
