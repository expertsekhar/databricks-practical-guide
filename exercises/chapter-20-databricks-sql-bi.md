# Chapter 20 Exercises — Databricks SQL, Lakehouse Analytics and BI Integration

Use GlobalMart as the enterprise case study.

## Exercise 1 — SQL analytics architecture
Design an architecture with Unity Catalog, Gold tables, SQL warehouses, dashboards and external BI clients. Identify identity boundaries and compute boundaries.

## Exercise 2 — Warehouse sizing and workload isolation
Classify executive dashboards, finance reporting, ad hoc analytics and data science queries. Propose warehouse sizing, scaling, auto-stop and workload isolation policies. Explain how you will validate the design using query profiles and concurrency data.

## Exercise 3 — Analytical data model
Design fact and dimension tables for sales analytics. Define grain, keys, slowly changing dimensions, conformed dimensions and metric ownership.

## Exercise 4 — Advanced SQL
Implement grouping sets, window functions, ranking, rolling aggregates and period-over-period comparisons. Validate totals against the source facts.

## Exercise 5 — Dashboard parameterisation
Build a parameterised query for region, date range and product category. Explain why parameter markers are safer than dynamic SQL string concatenation.

## Exercise 6 — BI connectivity
Document the connection requirements for a supported BI tool: server hostname, HTTP path, warehouse permissions, authentication, network path, refresh identity and secret management. Test access using the intended service identity.

## Exercise 7 — Semantic consistency
Create a metric catalogue for revenue, order count, units sold, average order value and gross margin. Define grain, filters, exclusions, owner, source and freshness.

## Exercise 8 — Performance investigation
Given a slow dashboard query, inspect scan volume, query plan, join strategy, shuffle, skew, queue time and warehouse utilisation. Propose improvements and capture before/after evidence.

## Exercise 9 — Cost and operations
Design a dashboard for warehouse utilisation, query latency, failure rate, queue time, cost allocation, idle time and scheduled refresh health.

## Suggested solutions and discussion points
- Warehouse access and data access are separate controls.
- Unity Catalog remains the authorization layer for governed data.
- Reusable Gold datasets and canonical metric definitions reduce semantic drift.
- Tune from query-profile evidence, not guesswork.
- Use supported OAuth/service-principal patterns and approved secret management.
- Set workload-specific service objectives and review compute cost alongside user experience.
