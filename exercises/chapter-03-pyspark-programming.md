# Chapter 03 — PySpark Programming Exercises

## Exercise 1 — Explicit schemas and transformations
1. Define a DataFrame for GlobalMart products with an explicit schema.
2. Add a derived column for a product category using `when` and `otherwise`.
3. Standardise string columns with `trim`, `lower`, and `initcap`.
4. Identify null values and create a data-quality summary.

## Exercise 2 — Joins and cardinality
1. Create customer, order, and product DataFrames.
2. Perform inner and left joins.
3. Identify customers without orders and orders without matching customer records.
4. Check whether the join keys are unique on the expected side.
5. Explain how duplicate keys can multiply rows in a join.

## Exercise 3 — Aggregations
1. Calculate order count and total spend per customer.
2. Calculate revenue by region and sales channel.
3. Use `countDistinct`, `sum`, `avg`, `min`, and `max`.
4. Explain the difference between row count and distinct customer count.

## Exercise 4 — Window functions
1. Rank customers by lifetime value within each region.
2. Calculate a running spend total for each customer ordered by transaction date.
3. Compare `row_number`, `rank`, and `dense_rank` when ties occur.
4. Explain why a window function preserves row-level detail while a groupBy aggregates rows.

## Exercise 5 — UDF and optimisation choices
1. Implement a string normalisation task using built-in Spark functions.
2. Implement the same logic as a Python UDF.
3. Compare the physical plans and discuss the Python execution boundary.
4. Explain why a single timing run on a small dataset is not sufficient evidence of a performance improvement.

## Extension challenge — GlobalMart customer 360
Build a customer-level analytical DataFrame combining customer profile, orders, and product categories. Include:
- Total spend and order count.
- Most recent purchase date.
- Average order value.
- Regional rank by spend.
- A data-quality indicator for missing profile attributes.

Document join assumptions, null handling, and the execution plan.
