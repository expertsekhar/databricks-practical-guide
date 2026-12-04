# Chapter 30 Exercises — Enterprise Architecture and Solution Design Patterns

Use the GlobalMart enterprise scenario to create an end-to-end solution blueprint. Treat the architecture as a set of decisions and interfaces, not merely a product diagram.

## Exercise 1 — Business capability map

Identify the business capabilities across commerce, customer, supply chain, procurement, finance, analytics and customer service. Map each capability to source systems, data products, consumers and accountable owners.

**Deliverable:** capability-to-data-product map.

## Exercise 2 — Workload classification

Classify each use case as batch, triggered incremental, streaming, federation, SQL/BI, ML, RAG, agentic application or data sharing. Document the freshness, latency, scale, security and recovery requirements that justify the choice.

**Challenge:** identify where a simpler pattern is preferable to continuous streaming.

## Exercise 3 — Enterprise reference architecture

Create a logical and physical architecture showing:
- Source systems and integration boundaries.
- Ingestion, Bronze/Silver/Gold and data-product layers.
- Unity Catalog, identity and governance.
- Processing, orchestration and CI/CD.
- BI, ML, GenAI, application and sharing consumers.
- Observability, FinOps, HA and DR controls.

## Exercise 4 — Data product contracts

Define a versioned contract for GlobalMart Sales. Include grain, keys, event time, schema, semantics, classification, quality rules, freshness, retention, owner and breaking-change policy.

Explain how contract tests are enforced before production promotion.

## Exercise 5 — Architecture decision records

Write three ADRs:
1. CDC/event streaming versus scheduled ingestion for orders.
2. Federation versus ingestion for a relational source.
3. Databricks SQL versus a separate serving store for an operational application.

For each ADR include context, decision, alternatives, trade-offs, assumptions, consequences and revisit triggers.

## Exercise 6 — Security and governance by design

Design workspace/account boundaries, catalog/schema ownership, service identities, secrets, network paths, row/column protection, audit and data retention. Include the access model for external partners and AI applications.

## Exercise 7 — NFR and cost validation

Build a test plan for performance, concurrency, freshness, availability, recovery, privacy and cost. Define measurable evidence and acceptance thresholds with accountable owners.

## Exercise 8 — Phased enterprise rollout

Create a roadmap that delivers one business-valued vertical slice first, then scales domains and workloads. Include dependencies, team capacity, decision gates, adoption and operational handover.

## Exercise 9 — Architecture review board simulation

Review a proposed design that uses continuous streaming for every source, one shared catalog for all domains, broad workspace admin access and a single large compute cluster.

Identify the risks and propose a more balanced design.

## Review questions

1. Why should enterprise architecture start with business capabilities and quality attributes?
2. What is the difference between a platform capability and a data product?
3. When is federation preferable to ingestion, and what trade-offs remain?
4. Why should analytical and transactional serving boundaries be explicit?
5. How do ADRs prevent architecture decisions from becoming undocumented assumptions?
6. Why are governance, observability, FinOps and DR cross-cutting concerns?
7. What evidence is required before an architecture is production-ready?

## Suggested solution guidance

- **Exercise 1:** assign one accountable business owner per domain product and identify all consumers.
- **Exercise 2:** choose streaming only where the business value of low latency offsets operational cost and complexity.
- **Exercise 3:** show both logical capabilities and deployable cloud-specific components; label cloud-specific substitutions.
- **Exercise 4:** include compatibility rules and consumer notification for contract changes.
- **Exercise 5:** document trade-offs rather than presenting one pattern as universally correct.
- **Exercise 6:** apply least privilege, separation of duties, data minimisation and auditable access.
- **Exercise 7:** use representative data volumes and concurrency; measure unit cost and end-to-end business outcomes.
- **Exercise 8:** deliver a vertical slice with ownership, support and SLOs before broad rollout.
- **Exercise 9:** challenge unnecessary streaming, centralised bottlenecks and excessive privileges; balance platform consistency with domain autonomy.
