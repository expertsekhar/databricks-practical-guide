# Chapter 28 — Databricks Observability, Monitoring and Operational Excellence

This chapter develops an operational observability model for the GlobalMart lakehouse. It connects platform telemetry, job and pipeline outcomes, data freshness, Spark execution diagnostics, model-serving signals, incident response and service-level objectives (SLOs).

## Learning objectives

- Design an observability strategy across platform, workload, data, AI, security and cost layers.
- Query account-level system tables for job and SQL workload health.
- Monitor Lakeflow pipeline event logs and data-quality expectations.
- Diagnose Spark execution problems using query plans, Spark UI, event logs and driver/executor logs.
- Define actionable SLIs, SLOs, alert thresholds, escalation paths and runbooks.
- Build an incident timeline and conduct a blameless post-incident review.

## GlobalMart scenario

GlobalMart runs daily order ingestion, near-real-time inventory updates, curated sales pipelines, SQL dashboards and a demand-forecasting endpoint. The operations team must detect failed or delayed workloads, stale data, query regressions and degraded inference before business users are affected.

## Notebooks

1. **System tables and platform observability** — discover available telemetry, inspect job-run history and analyse SQL query outcomes.
2. **Job, pipeline and data-quality monitoring** — build operational indicators for workflow reliability, pipeline events, freshness and expectation failures.
3. **Spark logs, metrics, tracing and incident response** — structure diagnostics, correlate symptoms and apply an incident-management workflow.

## Suggested execution order

Run the notebooks in sequence in a Unity Catalog-enabled Databricks workspace with access to the relevant system schemas. The examples include guarded discovery and synthetic fallbacks so that concepts can be explored where account telemetry is unavailable.

## Important environment notes

- System-table availability, permissions, retention and regional scope vary. Check the current account documentation and inspect schemas before relying on a column or table.
- The `system.lakeflow` schema is the current naming convention for Jobs and Pipelines system tables; older material may refer to `system.workflow`.
- The cross-workspace `system.lakeflow.pipeline_events` table is documented as Beta. A pipeline's own event log is an alternative.
- System-table records are historical operational telemetry, not a substitute for live endpoint health checks or real-time alert delivery.
- Do not export sensitive operational telemetry without access controls and a data-handling review.
- Notebooks are committed teaching assets and have not been executed in a live Databricks workspace.

## Further reading

- [System tables reference](https://docs.databricks.com/aws/en/admin/system-tables/)
- [Jobs system table reference](https://docs.databricks.com/aws/en/admin/system-tables/jobs)
- [Query history system table](https://docs.databricks.com/aws/en/admin/system-tables/query-history)
- [Monitor Lakeflow pipelines](https://docs.databricks.com/aws/en/ldp/observability)
- [Pipeline event log schema](https://docs.databricks.com/aws/en/ldp/monitor-event-log-schema)
- [Design an observability strategy](https://docs.databricks.com/aws/en/lakehouse-architecture/deployment-guide/observability)
