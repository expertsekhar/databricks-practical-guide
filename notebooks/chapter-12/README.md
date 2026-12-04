# Chapter 12 — Lakeflow Declarative Pipelines

This chapter introduces Databricks Lakeflow Spark Declarative Pipelines (formerly Delta Live Tables) as a declarative way to build, orchestrate and operate reliable batch and streaming data pipelines. The GlobalMart case study turns earlier ingestion patterns into a managed Bronze–Silver–Gold pipeline.

## Learning outcomes
- Explain declarative pipeline models and dependency graphs.
- Distinguish streaming tables from materialized views.
- Build pipelines using Python and SQL interfaces.
- Apply data quality expectations and quarantine patterns.
- Understand incremental processing and refresh behaviour.
- Configure environments, parameters and deployment settings.
- Monitor updates, event logs, lineage and quality metrics.

## GlobalMart scenario
GlobalMart receives order and customer events through Auto Loader. The pipeline preserves raw records in Bronze, validates and standardises Silver, and publishes sales metrics in Gold. Quality rules must be visible and actionable, and dependencies explicit.

## Repository contents
| File | Purpose |
|---|---|
| 01_lakeflow_pipeline_fundamentals.py | Declarative concepts, streaming tables and materialized views |
| 02_expectations_and_data_quality.py | Expectations, quarantine patterns and quality metrics |
| 03_globalmart_medallion_pipeline.py | End-to-end Bronze–Silver–Gold example |
| ../../exercises/chapter-12-lakeflow-pipelines.md | Practical exercises |
| ../../architecture/diagrams/chapter-12-declarative-pipeline.mmd | Declarative dependency graph |
| ../../architecture/diagrams/chapter-12-globalmart-medallion.mmd | GlobalMart medallion pipeline |

## Prerequisites
- Chapters 1–11, especially Delta Lake, Medallion architecture, Structured Streaming and Auto Loader.
- A Databricks workspace with pipeline-capable compute.
- Unity Catalog permissions and governed source/target locations.

## Core concepts
- **Declarative definition:** describe datasets and transformations; the pipeline engine determines dependency order and execution.
- **Streaming table:** incrementally processes data with streaming semantics; suitable for append-oriented ingestion and incremental transformations.
- **Materialized view:** stores a query result that the platform maintains and refreshes as inputs change. Incremental refresh depends on query support.
- **Expectation:** a quality rule that can be recorded, used to fail an update, or drop invalid rows.
- **Pipeline event log:** operational record of updates, progress, lineage and expectation metrics, subject to runtime and configuration.

## Implementation guidance
The notebooks use the Python entry point `pyspark.pipelines` and SQL declarative pipeline syntax. Exact APIs and features vary by runtime and pipeline channel. Confirm compatibility with your workspace release. A pipeline definition is not an ordinary notebook script to execute cell-by-cell; deploy it as source in a Lakeflow Declarative Pipeline. Replace illustrative catalog, schema and volume names with governed workspace resources.

The repository assets are committed as learning material and have not been executed against a live Databricks workspace as part of this commit.
