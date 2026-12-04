# Databricks notebook source
# MAGIC %md
# MAGIC # Chapter 01 — Databricks Foundations
# MAGIC
# MAGIC **Book:** Databricks: A Practical Guide by Example  
# MAGIC **Author:** Satya Sekhar Das Mandal  
# MAGIC **Scenario:** GlobalMart — fictional retail enterprise
# MAGIC
# MAGIC This notebook introduces the workspace-to-table workflow using a tiny synthetic dataset. It is designed to be imported into a Databricks workspace and executed from top to bottom.

# COMMAND ----------

# MAGIC %md
# MAGIC ## 1. Configure the lab
# MAGIC
# MAGIC Choose a catalog and schema that you are authorised to use. The defaults are illustrative; change them to match your workspace.

# COMMAND ----------

dbutils.widgets.text("catalog_name", "main", "Catalog")
dbutils.widgets.text("schema_name", "globalmart_lab", "Schema")
dbutils.widgets.dropdown("create_schema_if_missing", "true", ["true", "false"], "Create schema if missing")

catalog_name = dbutils.widgets.get("catalog_name").strip()
schema_name = dbutils.widgets.get("schema_name").strip()
create_schema_if_missing = dbutils.widgets.get("create_schema_if_missing") == "true"

if not catalog_name or not schema_name:
    raise ValueError("Catalog and schema names must not be empty.")

# Basic identifier validation prevents accidental malformed SQL identifiers.
import re
identifier_pattern = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")
if not identifier_pattern.fullmatch(catalog_name):
    raise ValueError("Catalog name must contain only letters, digits, and underscores, and must not start with a digit.")
if not identifier_pattern.fullmatch(schema_name):
    raise ValueError("Schema name must contain only letters, digits, and underscores, and must not start with a digit.")

print(f"Target: {catalog_name}.{schema_name}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 2. Create or select the schema
# MAGIC
# MAGIC Catalog creation is intentionally not automated. In many workspaces, catalog administration is restricted to platform administrators.

# COMMAND ----------

if create_schema_if_missing:
    spark.sql(f"CREATE SCHEMA IF NOT EXISTS `{catalog_name}`.`{schema_name}`")

spark.sql(f"USE CATALOG `{catalog_name}`")
spark.sql(f"USE SCHEMA `{schema_name}`")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 3. Create a small synthetic customer dataset
# MAGIC
# MAGIC These records are fictional and must not be replaced with real personal data.

# COMMAND ----------

from pyspark.sql import functions as F
from pyspark.sql.types import (
    StructType, StructField, StringType, DateType
)
from datetime import date

customer_schema = StructType([
    StructField("customer_id", StringType(), False),
    StructField("customer_name", StringType(), False),
    StructField("email", StringType(), False),
    StructField("city", StringType(), True),
    StructField("customer_segment", StringType(), True),
    StructField("signup_date", DateType(), True),
])

customer_rows = [
    ("C1001", "Aarav Sharma", "aarav.sharma@example.test", "Kolkata", "Consumer", date(2025, 1, 12)),
    ("C1002", "Mira Iyer", "mira.iyer@example.test", "Bengaluru", "Corporate", date(2025, 2, 3)),
    ("C1003", "Kabir Das", "kabir.das@example.test", "Hyderabad", "Consumer", date(2025, 2, 18)),
    ("C1004", "Anaya Nair", "anaya.nair@example.test", "Kochi", "Small Business", date(2025, 3, 9)),
    ("C1005", "Rohan Mehta", "rohan.mehta@example.test", "Mumbai", "Corporate", date(2025, 4, 21)),
]

customers_df = spark.createDataFrame(customer_rows, schema=customer_schema)
display(customers_df)

# COMMAND ----------

# MAGIC %md
# MAGIC ## 4. Inspect the DataFrame
# MAGIC
# MAGIC Review the schema, count, and a simple aggregation before persisting the data.

# COMMAND ----------

customers_df.printSchema()
print(f"Customer records: {customers_df.count()}")

display(
    customers_df.groupBy("city")
    .agg(F.count("*").alias("customer_count"))
    .orderBy(F.desc("customer_count"), "city")
)

# COMMAND ----------

# MAGIC %md
# MAGIC ## 5. Write the first Delta table
# MAGIC
# MAGIC Delta is the default table format for this example. The table is written to the selected catalog and schema.

# COMMAND ----------

table_name = "customers"
full_table_name = f"`{catalog_name}`.`{schema_name}`.`{table_name}`"

(customers_df.write
    .format("delta")
    .mode("overwrite")
    .option("overwriteSchema", "true")
    .saveAsTable(full_table_name))

print(f"Created table: {catalog_name}.{schema_name}.{table_name}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 6. Read and validate the Delta table

# COMMAND ----------

persisted_customers = spark.table(full_table_name)

actual_count = persisted_customers.count()
expected_count = len(customer_rows)

assert actual_count == expected_count, (
    f"Expected {expected_count} rows, found {actual_count}"
)

display(persisted_customers.orderBy("customer_id"))
print(f"Validation passed: {actual_count} rows")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 7. Explore table metadata

# COMMAND ----------

spark.sql(f"DESCRIBE DETAIL {full_table_name}").show(truncate=False)
spark.sql(f"DESCRIBE HISTORY {full_table_name}").show(truncate=False)

# COMMAND ----------

# MAGIC %md
# MAGIC ## 8. Query the table with SQL

# COMMAND ----------

spark.sql(f"""
SELECT
    customer_segment,
    COUNT(*) AS customer_count
FROM {full_table_name}
GROUP BY customer_segment
ORDER BY customer_count DESC
""").show()

# COMMAND ----------

# MAGIC %md
# MAGIC ## 9. Optional cleanup
# MAGIC
# MAGIC Run this cell only when you want to remove the table created by this lab.

# COMMAND ----------

# Uncomment to remove the sample table:
# spark.sql(f"DROP TABLE IF EXISTS {full_table_name}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Chapter checkpoint
# MAGIC
# MAGIC You have selected a catalog and schema, created a Spark DataFrame, persisted it as a Delta table, queried it with Spark and SQL, and validated the result.
# MAGIC
# MAGIC **Next:** introduce file-based ingestion and the Bronze layer of the GlobalMart medallion architecture.
