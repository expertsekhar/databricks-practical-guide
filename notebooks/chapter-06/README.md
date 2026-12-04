# Chapter 06 — Medallion Architecture and Lakehouse Engineering

## Learning objectives
- Explain the Bronze, Silver, and Gold layers and the contracts each layer serves.
- Build a repeatable batch pipeline using Delta tables.
- Preserve source records and ingestion metadata in Bronze.
- Cleanse, standardise, deduplicate, and validate records in Silver.
- Build business-ready aggregates in Gold.
- Implement and reason about SCD Type 1 and Type 2 dimensions.
- Add operational controls for incremental processing, auditability, and data quality.

## Prerequisites
Complete Chapters 01–05 or have equivalent Spark, SQL, and Delta Lake experience. Use a Databricks workspace with write access to the current catalog and schema.

## Notebooks
1. `01_bronze_ingestion.py` — generate source batches and land them as an append-oriented Bronze Delta table.
2. `02_silver_cleansing_and_quality.py` — standardise, validate, quarantine, and deduplicate data into Silver.
3. `03_gold_analytics_and_scd.py` — publish Gold metrics and demonstrate Type 1 and Type 2 dimension patterns.

## Table names
The notebooks use the following current-schema tables:
- `gm_ch06_bronze_orders`
- `gm_ch06_silver_orders`
- `gm_ch06_silver_orders_quarantine`
- `gm_ch06_gold_daily_sales`
- `gm_ch06_customer_scd1`
- `gm_ch06_customer_scd2`

The notebooks create or replace their own demonstration tables. Do not point them at production tables.

## Pipeline sequence
Run notebooks 1, 2, and 3 in order. Notebook 2 reads the Bronze table from notebook 1; notebook 3 reads the Silver table from notebook 2.

## Design principles
- Bronze is a traceable landing layer; do not silently discard source records.
- Silver applies quality rules and creates trusted, conformed records.
- Gold publishes business-oriented models and aggregates.
- A medallion architecture is a logical design pattern, not a mandatory physical layout.
- Incremental correctness requires stable keys, deterministic deduplication, and a documented late-arriving-data policy.
- SCD examples are instructional patterns; production implementations need concurrency, backfill, and source-change semantics designed explicitly.
