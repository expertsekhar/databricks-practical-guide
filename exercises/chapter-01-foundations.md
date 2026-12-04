# Chapter 01 — Databricks Foundations Exercises

Complete these after running the Chapter 01 notebook. Use only the synthetic GlobalMart records.

## Exercise 1 — Workspace and data objects
1. In your own words, distinguish a Databricks workspace, compute resource, catalog, schema, and table.
2. Identify which permissions you needed to run the notebook.
3. Explain why the lab does not automatically create a catalog.

## Exercise 2 — DataFrame exploration
1. Add two synthetic customer records with different cities and segments.
2. Display the schema and total row count.
3. Calculate the customer count by segment and by city.
4. Explain the difference between a DataFrame transformation and an action.

## Exercise 3 — Delta persistence
1. Write the DataFrame to a table named `customers_exercise`.
2. Read the table back and verify its row count.
3. Run `DESCRIBE DETAIL` and `DESCRIBE HISTORY`.
4. Explain what information the table history provides.

## Exercise 4 — Reproducible synthetic data
Run the generator with a fixed seed:

```bash
python datasets/generators/generate_globalmart_customers.py --count 50 --seed 42 --output /tmp/customers.csv
```

Run it again with the same arguments and compare the output. Then change the seed and explain the result.

## Extension challenge
Create a simple data-quality check that rejects missing customer IDs and duplicate customer IDs before writing the Delta table. Report the number of records rejected by each rule.

## Review questions
- Why is a schema useful when creating a Spark DataFrame?
- Why validate a table after writing it?
- Why should workspace-specific values be configurable rather than embedded in reusable notebooks?
- What additional controls would be required before turning this lab into a production ingestion pipeline?
