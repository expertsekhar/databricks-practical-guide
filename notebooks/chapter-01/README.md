# Chapter 01 — Databricks Foundations

## Learning objectives
By the end of this chapter, you should be able to:
- Explain the role of a Databricks workspace and compute.
- Create a catalog and schema when permitted.
- Create a small Spark DataFrame from synthetic GlobalMart records.
- Persist and query a Delta table.
- Inspect table metadata and validate row counts.

## Prerequisites
- Access to a Databricks workspace.
- Compute with Spark enabled.
- Permission to create a catalog, or an existing catalog and schema you are authorised to use.
- Basic Python and SQL familiarity.

## Notebook
Run `01_databricks_foundations.py` from top to bottom. It uses a small inline synthetic customer dataset and writes a Delta table to the configured schema.

## Configuration
The notebook exposes catalog and schema values as widgets. Set them to names approved for your workspace. Catalog creation is optional and is not attempted automatically; this avoids assuming administrative privileges.

## Expected outcome
A Delta table named `customers` containing the sample GlobalMart customer records, with a successful count and preview query.

## Cleanup
The final section shows how to drop the sample table. Run it only if you want to remove the table created by this lab.

## Notes
This is a foundational learning notebook, not a production ingestion pattern. Later chapters will introduce file-based ingestion, schema evolution, quality checks, and incremental processing.
