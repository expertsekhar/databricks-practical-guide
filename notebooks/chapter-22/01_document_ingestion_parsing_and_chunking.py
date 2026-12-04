# Databricks notebook source
# MAGIC %md
# MAGIC # Chapter 22.1 — Document Ingestion, Parsing and Chunking
# MAGIC
# MAGIC Prepare a governed knowledge corpus for GlobalMart RAG.

# COMMAND ----------
from pyspark.sql import functions as F, types as T

# COMMAND ----------
# MAGIC %md
# MAGIC ## 1. RAG data preparation lifecycle
# MAGIC
# MAGIC Document acquisition → parsing → normalisation → classification → chunking → metadata enrichment → Delta publication → index synchronisation. Preserve document identity, version, source URI, page/section and access classification throughout the pipeline.

# COMMAND ----------
# MAGIC %md
# MAGIC ## 2. Create a synthetic source corpus

# COMMAND ----------
source_docs = [
    ("DOC-1001","GlobalMart Television Warranty","Product P-101 has a two-year limited warranty covering manufacturing defects. Proof of purchase is required.","product","public_internal","2026-10-01","products/p101-warranty.pdf"),
    ("DOC-1002","GlobalMart Washing Machine Warranty","Product P-102 has a three-year motor warranty and a one-year parts warranty.","product","public_internal","2026-10-15","products/p102-warranty.pdf"),
    ("DOC-2001","Store Opening Procedure","Store managers must complete the opening checklist, inspect safety exits and record cash float verification before trading begins.","operations","restricted_operations","2026-09-20","operations/store-opening.pdf"),
    ("DOC-3001","Returns Policy","Eligible unused products may be returned within the published return window with proof of purchase. Exceptions require manager approval.","policy","public_internal","2026-11-01","policies/returns.pdf"),
]
schema = T.StructType([
    T.StructField("document_id",T.StringType(),False),
    T.StructField("title",T.StringType(),False),
    T.StructField("content",T.StringType(),False),
    T.StructField("category",T.StringType(),False),
    T.StructField("access_tier",T.StringType(),False),
    T.StructField("effective_date",T.StringType(),False),
    T.StructField("source_uri",T.StringType(),False),
])
documents = spark.createDataFrame(source_docs,schema).withColumn(
    "effective_date",F.to_date("effective_date")
).withColumn("ingested_at",F.current_timestamp()).withColumn("document_version",F.lit("1"))
display(documents)

# COMMAND ----------
# MAGIC %md
# MAGIC ## 3. Parsing real enterprise documents
# MAGIC
# MAGIC In production, ingest from approved cloud object storage, SharePoint or other enterprise sources. Use a supported parser for PDF, DOCX, HTML and scanned files. OCR quality, tables, headers, footers and page boundaries must be checked. Databricks document parsing capabilities and AI functions are runtime/region dependent; ai_parse_document and ai_prep_search are evolving capabilities and may be Beta. Use the currently documented interface for your workspace.

# COMMAND ----------
# MAGIC %md
# MAGIC ## 4. Chunk text with overlap
# MAGIC
# MAGIC The simple character-based chunker below is deterministic for the teaching corpus. For production, prefer token-aware or semantic chunking and preserve section/page context. Test chunk sizes against retrieval metrics rather than assuming one universal optimum.

# COMMAND ----------
def chunk_text(text, chunk_size=420, overlap=80):
    text = " ".join((text or "").split())
    if not text:
        return []
    if chunk_size <= overlap:
        raise ValueError("chunk_size must be greater than overlap")
    chunks, start = [], 0
    while start < len(text):
        end = min(start + chunk_size, len(text))
        chunks.append(text[start:end])
        if end == len(text):
            break
        start = end - overlap
    return chunks

# COMMAND ----------
chunk_rows = []
for row in documents.collect():
    parts = chunk_text(row["content"], chunk_size=420, overlap=80)
    for index, part in enumerate(parts):
        chunk_rows.append((
            row["document_id"], row["title"], index, part,
            row["category"], row["access_tier"], row["effective_date"],
            row["source_uri"], row["document_version"]
        ))

chunk_schema = T.StructType([
    T.StructField("document_id",T.StringType(),False),
    T.StructField("title",T.StringType(),False),
    T.StructField("chunk_index",T.IntegerType(),False),
    T.StructField("chunk_text",T.StringType(),False),
    T.StructField("category",T.StringType(),False),
    T.StructField("access_tier",T.StringType(),False),
    T.StructField("effective_date",T.DateType(),True),
    T.StructField("source_uri",T.StringType(),False),
    T.StructField("document_version",T.StringType(),False),
])
chunks = spark.createDataFrame(chunk_rows,chunk_schema).withColumn(
    "chunk_id",F.concat_ws("::","document_id",F.col("chunk_index").cast("string"))
).withColumn("indexed_at",F.current_timestamp())
display(chunks)

# COMMAND ----------
# MAGIC %md
# MAGIC ## 5. Add retrieval context and quality checks

# COMMAND ----------
chunks = chunks.withColumn(
    "search_text",
    F.concat_ws("\n",F.concat(F.lit("Document: "),F.col("title")),
                F.concat(F.lit("Category: "),F.col("category")),
                F.concat(F.lit("Content: "),F.col("chunk_text")))
)
display(chunks.agg(
    F.count("*").alias("chunk_count"),
    F.sum(F.when(F.length("chunk_text") == 0,1).otherwise(0)).alias("empty_chunks"),
    F.countDistinct("document_id").alias("documents")
))

# COMMAND ----------
# MAGIC %md
# MAGIC ## 6. Publish the source Delta table
# MAGIC
# MAGIC Replace the catalog and schema with an approved Unity Catalog location. For standard AI Search Delta Sync indexes, enable Change Data Feed on the source table as required by the endpoint configuration.

# COMMAND ----------
# MAGIC %sql
# MAGIC -- CREATE SCHEMA IF NOT EXISTS main.genai;
# MAGIC -- ALTER TABLE main.genai.globalmart_knowledge_chunks
# MAGIC -- SET TBLPROPERTIES (delta.enableChangeDataFeed = true);

# COMMAND ----------
# MAGIC %python
# MAGIC # Example write after setting the approved catalog/schema:
# MAGIC # (chunks.write.format("delta").mode("overwrite")
# MAGIC #  .option("overwriteSchema","true")
# MAGIC #  .saveAsTable("main.genai.globalmart_knowledge_chunks"))

# COMMAND ----------
# MAGIC %md
# MAGIC ## 7. Production ingestion controls
# MAGIC - Use stable document and chunk identifiers for idempotent processing.
# MAGIC - Track source version, modified time, checksum and ingestion status.
# MAGIC - Detect deletions and superseded versions; remove obsolete chunks from retrieval.
# MAGIC - Preserve source URI, page and section citations.
# MAGIC - Enforce source ACLs and document-level classification.
# MAGIC - Quarantine corrupt, encrypted or unsupported documents.
# MAGIC - Measure parse failures, chunk counts and source-to-index freshness.
# MAGIC
# MAGIC ## Key takeaways
# MAGIC RAG quality begins with document quality. Chunking, metadata, versioning, source lineage and access classification are core parts of the retrieval system, not optional enrichment.
