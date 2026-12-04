# Chapter 16 Exercises — Databricks Generative AI and LLM Applications

Use the GlobalMart operations knowledge assistant as the reference application. Use synthetic or approved de-identified data.

## Exercise 1 — Prompt contract
Write a system and user prompt for a late-delivery support case. The response must:
- distinguish verified facts from missing information;
- cite the policy or procedure identifiers supplied in context;
- never promise compensation;
- return a machine-validated JSON structure.

Create at least five test cases, including missing carrier data and conflicting source text.

## Exercise 2 — Model endpoint integration
Connect to an approved Databricks Model Serving endpoint using the current SDK/API contract. Record:
- endpoint and model identifier;
- authentication method;
- request/response schema;
- timeout and retry policy;
- rate limit and error handling;
- data classification permitted for inference.

Never commit tokens or credentials to the repository.

## Exercise 3 — RAG corpus preparation
Ingest a set of GlobalMart policy and SOP documents. Preserve source URI, version, owner, classification and effective date. Compare fixed-size, overlap-based chunking with heading-aware chunking. Explain how you handle tables and documents with frequent revisions.

## Exercise 4 — Retrieval evaluation
Create a labelled query set with expected source documents. Calculate Recall@k and Precision@k. Review cases where the correct source is retrieved but appears below the context window limit. Propose a reranking strategy and discuss its latency and cost.

## Exercise 5 — Authorization-aware retrieval
Design a test in which two employees have different document permissions. Demonstrate that retrieval filters are applied before content is passed to the LLM. Explain why hiding a citation after generation is not an access-control mechanism.

## Exercise 6 — Grounded answer evaluation
For a representative set of generated answers, label:
- factual claim support;
- citation correctness;
- completeness;
- refusal correctness when evidence is missing;
- unsafe or unauthorized disclosure.

Compare human review with model-assisted scoring. Explain how you would adjudicate disagreements.

## Exercise 7 — Production architecture and SLOs
Design a production architecture with identity, ingestion, Delta source tables, embedding endpoint, Vector Search, Model Serving, application orchestration, telemetry and human escalation. Define SLOs for availability, p95 latency, retrieval freshness, answer quality and cost per resolved case.

## Exercise 8 — Change management
Describe the regression tests required when changing any of the following: base LLM, embedding model, chunking strategy, prompt template, retrieval top-k, source document version or safety policy.

## Suggested solutions and discussion points
- Keep system instructions separate from retrieved content and user-provided text.
- Treat model output and retrieved documents as untrusted input.
- Apply authorization before retrieval results enter the prompt.
- Measure retrieval and generation separately; a fluent answer can still be unsupported.
- Keep a versioned evaluation set and use staged deployment with rollback criteria.
- Do not assume RAG guarantees factuality, privacy or compliance.
