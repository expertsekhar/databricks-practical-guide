# Databricks notebook source
# MAGIC %md
# MAGIC # Chapter 22.2 — Databricks AI Search Index and Retrieval
# MAGIC
# MAGIC Build the retrieval layer over the GlobalMart knowledge Delta table.

# COMMAND ----------
# MAGIC %md
# MAGIC ## 1. AI Search concepts
# MAGIC
# MAGIC An AI Search endpoint serves one or more indexes. A Delta Sync index follows a source table and can incrementally synchronise changes. A Direct Vector Access index is updated by the application through API/SDK operations. Choose managed embeddings or self-managed embeddings based on control, cost and operational needs.

# COMMAND ----------
# MAGIC %md
# MAGIC ## 2. Requirements and design decisions
# MAGIC - Unity Catalog-enabled workspace.
# MAGIC - Serverless compute enabled for supported index configurations.
# MAGIC - Source Delta table with a stable primary key and searchable text.
# MAGIC - Change Data Feed enabled for standard Delta Sync endpoint configurations.
# MAGIC - Approved embedding model endpoint if using managed embeddings.
# MAGIC - A three-level index name: catalog.schema.index_name.
# MAGIC - Index only required columns; include metadata needed for filtering and citations.

# COMMAND ----------
# MAGIC %md
# MAGIC ## 3. Configure names and parameters

# COMMAND ----------
CATALOG = "main"
SCHEMA = "genai"
SOURCE_TABLE = f"{CATALOG}.{SCHEMA}.globalmart_knowledge_chunks"
INDEX_NAME = f"{CATALOG}.{SCHEMA}.globalmart_knowledge_index"
AI_SEARCH_ENDPOINT = "globalmart-ai-search"
PRIMARY_KEY = "chunk_id"
TEXT_COLUMN = "search_text"

print({"source_table":SOURCE_TABLE,"index_name":INDEX_NAME,"endpoint":AI_SEARCH_ENDPOINT})

# COMMAND ----------
# MAGIC %md
# MAGIC ## 4. Create endpoint and Delta Sync index
# MAGIC
# MAGIC The setup call below is intentionally a deployment template. The SDK class/method surface can differ by package release; check the current AI Search Python SDK reference and workspace examples before enabling it. Older examples may use VectorSearchClient; the current AI Search SDK uses AISearchClient while REST paths may retain vector-search terminology.
# MAGIC
# MAGIC Standard endpoint index setup typically follows: create endpoint → wait until ready → create Delta Sync index with primary key and text column → wait for index readiness → query. Do not create production endpoints automatically from every notebook run.

# COMMAND ----------
# MAGIC %python
# MAGIC # %pip install databricks-ai-search
# MAGIC # dbutils.library.restartPython()
# MAGIC #
# MAGIC # Illustrative SDK setup; confirm exact arguments for the pinned SDK release:
# MAGIC # from databricks.ai_search.client import AISearchClient
# MAGIC # client = AISearchClient()
# MAGIC # client.create_endpoint(name=AI_SEARCH_ENDPOINT, endpoint_type="STANDARD")
# MAGIC # client.create_delta_sync_index(
# MAGIC #     endpoint_name=AI_SEARCH_ENDPOINT,
# MAGIC #     index_name=INDEX_NAME,
# MAGIC #     source_table_name=SOURCE_TABLE,
# MAGIC #     pipeline_type="TRIGGERED",
# MAGIC #     primary_key=PRIMARY_KEY,
# MAGIC #     embedding_source_column=TEXT_COLUMN,
# MAGIC #     embedding_model_endpoint_name="<approved-embedding-endpoint>"
# MAGIC # )

# COMMAND ----------
# MAGIC %md
# MAGIC ## 5. Sync and readiness
# MAGIC
# MAGIC Triggered sync is useful when the pipeline controls update windows. Continuous sync can reduce freshness delay but has higher ongoing compute cost. Storage-optimized endpoints have different sync behaviour and feature constraints. Monitor index state and freshness before serving traffic.

# COMMAND ----------
# MAGIC %python
# MAGIC # Example operational calls; method names/arguments are SDK-version dependent:
# MAGIC # index = client.get_index(INDEX_NAME)
# MAGIC # index.sync()
# MAGIC # print(index.describe())

# COMMAND ----------
# MAGIC %md
# MAGIC ## 6. Query retrieval — semantic and hybrid
# MAGIC
# MAGIC AI Search supports approximate nearest-neighbour vector search and hybrid keyword/similarity search. Hybrid search is useful for exact identifiers such as product SKUs, policy numbers and model codes as well as semantic concepts. Query filters can restrict results by indexed metadata columns.

# COMMAND ----------
# MAGIC %python
# MAGIC # Example SDK query pattern; validate method arguments against the installed SDK:
# MAGIC # results = index.similarity_search(
# MAGIC #     query_text="What is the warranty period for television P-101?",
# MAGIC #     columns=["chunk_id","document_id","title","chunk_text",
# MAGIC #              "category","access_tier","source_uri"],
# MAGIC #     num_results=5
# MAGIC # )
# MAGIC # display(results)
# MAGIC #
# MAGIC # For exact SKU retrieval, compare hybrid and vector-only results.
# MAGIC # Apply metadata filters for access_tier/category where appropriate.

# COMMAND ----------
# MAGIC %md
# MAGIC ## 7. Retrieval evaluation
# MAGIC - Recall@k: did the expected evidence appear in the top k results?
# MAGIC - Precision@k: how many retrieved results were relevant?
# MAGIC - MRR: how highly ranked was the first relevant result?
# MAGIC - nDCG: did ranking place the most relevant evidence higher?
# MAGIC - Filter correctness: were unauthorised or out-of-scope documents excluded?
# MAGIC - Freshness: did the index reflect the latest approved source version?

# COMMAND ----------
# MAGIC %md
# MAGIC ## 8. Retrieval tuning
# MAGIC - Compare chunk sizes and overlap.
# MAGIC - Compare managed and self-managed embeddings where appropriate.
# MAGIC - Compare vector-only and hybrid retrieval.
# MAGIC - Tune top-k, metadata filters and reranking.
# MAGIC - Preserve document and chunk identifiers for citations.
# MAGIC - Test exact identifiers, paraphrases, misspellings and ambiguous questions.
# MAGIC - Inspect failed queries and user feedback.
# MAGIC
# MAGIC ## Key takeaways
# MAGIC AI Search provides the retrieval engine, but index design and retrieval evaluation determine whether the right evidence reaches the model. Choose sync mode, embeddings and search type based on measured requirements.
