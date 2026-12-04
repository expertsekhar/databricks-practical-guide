# Chapter 27 — Databricks FinOps, Cost Optimisation and Capacity Management

## Learning objectives
- Explain the main cost drivers across Databricks compute, SQL, pipelines, AI and storage workloads.
- Query billable usage from `system.billing.usage` and interpret usage metadata, identity metadata, SKU and product fields.
- Attribute usage to business units, products, projects, environments and owners using consistent tags and usage policies.
- Build a repeatable cost-monitoring dataset and management dashboard.
- Distinguish DBU consumption from cloud infrastructure charges, negotiated discounts, taxes and the final invoice.
- Right-size jobs, interactive compute, SQL warehouses, serverless workloads and AI serving endpoints.
- Evaluate performance and cost together using representative workload benchmarks.
- Establish budgets, alerts, guardrails, capacity plans and FinOps operating rhythms.
- Measure unit economics such as cost per pipeline run, million rows processed, dashboard query, prediction and business transaction.

## GlobalMart scenario
GlobalMart's Databricks footprint now supports retail ingestion, inventory analytics, BI, demand forecasting and GenAI applications. Finance sees a growing invoice but cannot consistently identify which business capabilities, teams and workloads drive consumption. The chapter creates a FinOps model that connects billing records to workload owners, service outcomes and optimisation actions.

## Notebook sequence
1. **Billing system tables and cost attribution** — usage records, tags, SKU/product breakdown, pricing joins, cost allocation and dashboards.
2. **Compute right-sizing and workload economics** — workload profiles, cluster and warehouse sizing, serverless comparisons, performance benchmarking and unit economics.
3. **Budgets, capacity planning and FinOps operating model** — guardrails, alerts, forecasts, anomaly response, showback/chargeback and governance.

## Prerequisites
- Chapters 8–9: Unity Catalog governance and Databricks Workflows
- Chapters 13 and 20: performance optimisation and Databricks SQL
- Chapter 26: production engineering and CI/CD
- Basic cloud billing, SQL and operational finance concepts

## Key concepts
| Concept | Meaning |
|---|---|
| DBU | Databricks usage unit; consumption measure whose price varies by product, cloud, edition and contract |
| Cloud infrastructure cost | Underlying cloud resources, where separately billed; not always included in the Databricks invoice |
| SKU | Billable product/compute category used in usage and pricing records |
| Usage attribution | Assigning usage to a team, project, environment, workload or owner |
| Unit economics | Cost normalised by a meaningful unit of business or technical output |
| Showback | Reporting consumption to owners without directly charging their budgets |
| Chargeback | Allocating consumption to a cost centre or business budget |
| FinOps | Continuous collaboration between engineering, finance and business teams to maximise value from technology spend |

## Databricks cost data sources
The main account-level billing source is `system.billing.usage`. It includes usage quantities, SKU, time windows, resource metadata, identity metadata, custom tags and product attribution fields. `system.billing.list_prices` provides published list-price history. Use these tables for analysis, while reconciling to the commercial contract and cloud provider invoice for actual payable cost.

Other useful system tables include:
- `system.query.history` for SQL query activity and duration;
- `system.compute.warehouses` and `system.compute.warehouse_events` for warehouse configuration and lifecycle events;
- `system.compute.clusters` and `system.compute.node_timeline` for supported classic compute configuration/utilisation analysis;
- job, pipeline, model-serving and other product-specific system tables where available.

System-table coverage varies by cloud, region, product and feature. Some records arrive with delay, and billing corrections can append adjustment records. Validate schemas and permissions in the target account before productionising queries.

## FinOps design principles
1. **Measure before optimising:** establish a representative baseline for cost, duration, throughput and reliability.
2. **Tag before scale:** apply owner, cost centre, product, environment and workload tags before workloads run.
3. **Optimise for value:** a faster workload is not automatically cheaper; compare cost per successful business outcome.
4. **Use fit-for-purpose compute:** choose job compute, serverless, SQL warehouses, interactive compute or serving resources according to workload characteristics and regional availability.
5. **Automate guardrails:** use policies, budgets, alerts, permissions, timeouts and lifecycle controls.
6. **Protect reliability:** do not reduce resources below the level needed to meet freshness, latency, concurrency and recovery objectives.
7. **Review continuously:** treat FinOps as an operating process, not a one-time cost-cutting exercise.

## Execution note
The notebooks contain illustrative SQL, synthetic GlobalMart workloads and planning models. System-table queries require appropriate account/workspace permissions and available system tables. Published list prices are not necessarily the negotiated prices on an enterprise contract. No live account billing data was accessed and no live compute benchmark was run.
