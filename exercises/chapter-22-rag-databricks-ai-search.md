# Chapter 22 Exercises — RAG with Databricks AI Search

Use the GlobalMart employee knowledge assistant as the scenario.

## Exercise 1 — Source inventory and classification
Inventory product manuals, warranty PDFs, policy documents and store procedures. Define owner, source URI, version, effective date, classification, ACL and retention rules for each source type.

## Exercise 2 — Document parsing
Design a parsing pipeline for digital PDFs, scanned PDFs, DOCX and HTML. Include OCR, table extraction, page/section metadata, parse-quality checks and quarantine handling.

## Exercise 3 — Chunking experiment
Create small, medium and large chunk variants with different overlap. Evaluate retrieval recall@k, precision@k and citation quality. Explain how document structure and query type influence chunking.

## Exercise 4 — AI Search index strategy
Compare managed embeddings, self-managed embeddings and Direct Vector Access. Choose an index type and sync mode for a knowledge base updated every 15 minutes and another updated nightly. Include compute cost, freshness and operational complexity.

## Exercise 5 — Semantic versus hybrid retrieval
Test natural-language questions and exact product SKUs. Compare vector-only and hybrid search. Measure whether the expected evidence appears in the top 3 and top 5 results.

## Exercise 6 — Permission-aware retrieval
Design a metadata and entitlement model that prevents store managers from retrieving HR documents or another tenant's data. Explain how identity is propagated and where authorization is enforced.

## Exercise 7 — Grounded answer generation
Build a prompt that answers only from retrieved evidence, abstains when evidence is missing and cites source identifiers. Test conflicting documents, false premises and prompt injection.

## Exercise 8 — RAG evaluation
Create a labelled evaluation set with answerable, unanswerable, ambiguous, adversarial and stale-document questions. Measure retrieval recall, answer correctness, faithfulness, citation validity, abstention and latency.

## Exercise 9 — Operations and governance
Define monitoring for source ingestion, index freshness, query latency, retrieval quality, token cost, endpoint availability, user feedback and security incidents. Create rollback and incident procedures.

## Suggested solution principles
- Preserve source identity, version, page/section and ACL metadata.
- Measure chunking and retrieval changes against a stable test set.
- Use hybrid search when exact identifiers matter.
- Enforce access control before evidence is supplied to the model.
- Validate citations against the retrieved result set.
- Treat retrieved text as untrusted and evaluate prompt-injection resilience.
- Re-evaluate after any material source, embedding, index, prompt or model change.
