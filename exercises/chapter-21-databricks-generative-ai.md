# Chapter 21 Exercises — Databricks Generative AI, Mosaic AI and LLM Applications

Use GlobalMart's internal product and policy assistant as the recurring scenario.

## Exercise 1 — Model access decision
Compare Foundation Model APIs, approved external model endpoints, custom Model Serving and batch inference. Select a pattern for (a) interactive product support, (b) nightly product-description enrichment and (c) a latency-sensitive contact-centre assistant. Explain region, throughput, quality, security and cost constraints.

## Exercise 2 — Prompt contract
Write a system prompt and user template for a product assistant. Define source-of-truth rules, refusal behaviour, citation requirements and a structured response schema. Include adversarial examples that attempt to override the instructions.

## Exercise 3 — Structured output validation
Define a JSON schema for a product response with answer, evidence identifiers, confidence and escalation flag. Design validation and retry behaviour for malformed or unsupported responses.

## Exercise 4 — Evaluation dataset
Create at least 30 representative questions spanning answerable, unanswerable, ambiguous, stale and adversarial cases. Define expected evidence and scoring rubrics. Include human review for a sample of outputs.

## Exercise 5 — Model and prompt comparison
Compare two approved models and two prompt versions using the same evaluation set. Report correctness, groundedness, relevance, safety, latency and estimated cost. Explain trade-offs rather than selecting a model on a single score.

## Exercise 6 — Batch inference
Design a batch workflow to enrich product descriptions. Include partitioning, rate limiting, retries, idempotency, schema validation, cost limits and dead-letter handling.

## Exercise 7 — Production architecture
Draw a control-plane/data-plane architecture. Include identity, model access governance, prompt registry, approved context, model endpoint, response validation, telemetry and human escalation.

## Exercise 8 — LLMOps operations
Define service objectives and alert thresholds for latency, availability, error rate, token consumption, quality, safety incidents and cost per request. Explain how you would roll back a prompt or model release.

## Exercise 9 — Responsible AI
Prepare a risk assessment covering sensitive data, prompt injection, harmful output, hallucination, over-reliance, data retention, model provider terms and human oversight.

## Suggested solution principles
- Choose models based on evaluated task performance and operational constraints.
- Version prompts, models, evaluation sets and dependencies.
- Treat user input and retrieved documents as untrusted.
- Apply authorization outside the model; never rely on prompt instructions as the access-control boundary.
- Use human review for consequential or low-confidence outcomes.
- Re-evaluate whenever a model, prompt, tool, retrieval source or policy changes.
