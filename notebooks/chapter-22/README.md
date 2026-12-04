# Chapter 22 — Retrieval-Augmented Generation (RAG) with Databricks AI Search

## Learning objectives
- Explain RAG architecture and how it grounds LLM responses.
- Ingest, parse, clean and chunk enterprise documents.
- Design metadata-rich Delta knowledge tables.
- Create and operate Databricks AI Search indexes.
- Retrieve evidence using semantic and hybrid search.
- Assemble grounded prompts, cite sources and evaluate retrieval and generation.
- Secure, monitor and continuously improve a production RAG application.

## GlobalMart scenario
GlobalMart wants an employee knowledge assistant that answers questions from approved product specifications, warranty documents, operational procedures and policies. The solution must preserve source references, filter by document permissions and refuse to invent unsupported facts.

## Notebook sequence
1. Document ingestion, parsing, chunking and Delta knowledge tables.
2. Databricks AI Search index setup, retrieval and hybrid search.
3. Grounded generation, evaluation, security and RAG operations.

## Platform notes
Databricks AI Search is the current product name for Databricks Vector Search. Some SDK packages, REST paths, CLI commands and resource names retain the former Vector Search terminology. Current AI Search supports Delta Sync indexes and Direct Vector Access indexes; embedding strategies and endpoint modes have different requirements. Standard Delta Sync configurations require Unity Catalog and serverless compute, and source-table Change Data Feed requirements apply to standard endpoints. Verify current cloud-specific documentation before deployment.

The code uses explicit configuration placeholders and guarded setup sections. Do not commit credentials. API and SDK interfaces evolve; pin the package/runtime version and validate calls in a non-production workspace.

The notebooks are instructional source assets and have not been executed in a live Databricks workspace.
