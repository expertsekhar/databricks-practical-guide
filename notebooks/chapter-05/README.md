# Chapter 05 — Delta Lake Fundamentals

## Learning objectives
- Explain how Delta Lake combines Parquet data files with a transaction log.
- Describe ACID guarantees and snapshot-based table reads.
- Create and inspect Delta tables.
- Apply INSERT, UPDATE, DELETE, and MERGE operations.
- Understand schema enforcement and controlled schema evolution.
- Query table history and older versions using Time Travel.
- Explain OPTIMIZE and VACUUM, including their operational risks.

## Prerequisites
- Chapters 01–04 or equivalent Spark DataFrame and SQL experience.
- A Databricks workspace with a writable catalog/schema.
- Delta Lake support (included in Databricks).

## Notebooks
1. `01_delta_tables_and_transaction_log.py` — create Delta tables, inspect metadata and history, and compare formats conceptually.
2. `02_delta_dml_merge_and_time_travel.py` — INSERT, UPDATE, DELETE, MERGE, and Time Travel.
3. `03_schema_evolution_maintenance_and_reliability.py` — schema enforcement/evolution, OPTIMIZE, VACUUM safety, and operational practices.

## Setup
The notebooks create demo tables in the current catalog and schema. Before running, confirm that your session is using a schema where you have permission to create and modify tables. The table names are prefixed with `gm_ch05_`.

## Important operational cautions
- Delta transaction logs are part of the table's correctness and must not be manually edited or deleted.
- Time Travel depends on retained data files and transaction logs; it is not a substitute for a backup or long-term archival policy.
- VACUUM physically removes unreferenced data files beyond the retention threshold. Never disable retention safety checks or run aggressive retention settings in production without a reviewed recovery and streaming plan.
- OPTIMIZE and other maintenance operations have compute and storage costs. Run them based on measured workload needs.
- Syntax and feature availability can vary with Databricks Runtime and Delta Lake version.
