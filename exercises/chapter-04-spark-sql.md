# Chapter 04 — Spark SQL Exercises

## Exercise 1 — Views and scope
1. Create a local temporary view from a customer DataFrame.
2. Create a global temporary view and query it through the `global_temp` namespace.
3. Explain the lifecycle and scope of each view.
4. Explain why neither view is a substitute for a persistent governed table.

## Exercise 2 — CTEs and joins
1. Write a CTE that calculates total spend per customer.
2. Join the result to customer attributes.
3. Return customers with no orders using a left anti join or an equivalent SQL pattern.
4. Explain how duplicate join keys can change result cardinality.

## Exercise 3 — Grouping analytics
1. Calculate revenue by region and channel.
2. Add regional subtotals and a grand total using GROUPING SETS.
3. Repeat the hierarchy using ROLLUP.
4. Use CUBE and explain how the number of grouping combinations grows with dimensions.
5. Interpret GROUPING and GROUPING_ID in subtotal rows.

## Exercise 4 — Window functions
1. Rank customers by lifetime spend within each region.
2. Calculate a running revenue total ordered by transaction date.
3. Compare ROW_NUMBER, RANK, and DENSE_RANK when ties occur.
4. Explain the difference between a window calculation and GROUP BY.

## Exercise 5 — Query optimisation
1. Run EXPLAIN FORMATTED on a join and aggregation.
2. Identify scan, filter, join, aggregate, and exchange operators where present.
3. Inspect the AQE configuration.
4. Run the query and inspect the Spark UI for jobs, stages, shuffle read/write, and task skew.
5. Explain why an execution plan alone does not establish actual runtime performance.

## Extension challenge — Executive sales cockpit
Create a SQL query that returns revenue by region, channel, and month, including regional subtotals and a grand total. Add a customer ranking within each region. Document the grouping semantics, window ordering, join assumptions, and query plan.
