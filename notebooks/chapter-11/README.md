# Chapter 11 — Databricks Auto Loader and Advanced Data Ingestion

This chapter develops scalable, incremental file ingestion patterns using Databricks Auto Loader. The GlobalMart case study receives customer, product and order files from multiple source systems and lands them reliably in Bronze Delta tables.

## Learning outcomes

- Explain Auto Loader's cloudFiles source and incremental file discovery.
- Compare directory listing and file notification approaches.
- Configure schema inference, schema hints and schema evolution.
- Capture unexpected fields with a rescued-data column.
- Use durable schema and streaming checkpoint locations.
- Build reusable ingestion patterns for multiple source feeds.
- Handle malformed records, replay and operational failures.
- Monitor throughput, backlog, schema changes and ingestion quality.

## GlobalMart ingestion scenario

GlobalMart receives files from point-of-sale systems, e-commerce platforms and supplier applications. Files can arrive late, have varying sizes, contain new columns or include malformed records. The ingestion framework must preserve source evidence, avoid silently losing unexpected data and support controlled schema changes.

## Repository contents

| File | Purpose |
|---|---|
| `01_autoloader_fundamentals.py` | cloudFiles source, discovery modes, schema and checkpoint setup |
| `02_schema_evolution_and_rescued_data.py` | Schema hints, evolution modes, rescued data and malformed records |
| `03_production_ingestion_framework.py` | Parameterised multi-source ingestion, monitoring and operational controls |
| `../../exercises/chapter-11-autoloader-ingestion.md` | Practical exercises |
| `../../architecture/diagrams/chapter-11-autoloader-ingestion.mmd` | Auto Loader ingestion flow |
| `../../architecture/diagrams/chapter-11-schema-evolution.mmd` | Schema evolution and rescued-data flow |

## Prerequisites

- Chapters 1–10, especially Delta Lake, Medallion architecture, Workflows and Structured Streaming.
- A Databricks workspace with Auto Loader support.
- Cloud object storage and permissions configured through approved Unity Catalog or workspace mechanisms.
- A governed landing location, schema location and checkpoint location.
- For file notification mode, the required cloud event and notification permissions.

## Key design principles

1. **Separate locations:** source landing, Auto Loader schema state and streaming checkpoint have different purposes. Do not reuse one path for all three.
2. **Preserve source evidence:** retain ingestion timestamps, source file metadata and rescued data for investigation.
3. **Treat schema changes as events:** schema evolution can stop a stream so it can restart with the updated schema. Design job retries and alerts accordingly.
4. **Make ingestion repeatable:** checkpointing tracks discovered and processed files. Replays and checkpoint resets must be deliberate.
5. **Use governed access:** prefer approved external locations, volumes and managed identities over embedded credentials.
6. **Validate at the right layer:** Auto Loader handles incremental file discovery and parsing; business validation and deduplication belong in downstream quality layers.

## Execution guidance

Paths and catalog names in the notebooks are placeholders. Replace them with locations approved for your workspace. Start with a development feed and a dedicated checkpoint. For file notification mode, configure the cloud-side event infrastructure and permissions before enabling it.

Auto Loader capabilities and configuration options vary by cloud provider and Databricks Runtime. Validate notification modes, schema evolution options and file format support against your workspace documentation.

The examples are committed as learning assets and have not been executed against a live Databricks workspace as part of this commit.
