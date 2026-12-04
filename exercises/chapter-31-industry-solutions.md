# Chapter 31 Exercises — Industry Solutions and Enterprise Use Cases

Use the reference industries in this chapter to create a solution blueprint that links business outcomes to governed data and operational adoption. All examples are educational; regulated or safety-critical deployments require domain, legal, privacy and security approval.

## Exercise 1 — Retail demand and inventory

Design a demand and inventory data product for a multi-store retailer.

Include:
- Product, store, promotion, price, sales and inventory entities.
- Batch and event ingestion choices.
- Stockout, sell-through, forecast error and days-of-cover metrics.
- Data quality, late-arriving events and inventory reconciliation.
- A workflow that routes replenishment recommendations to planners.

**Deliverable:** logical architecture, data contract and measurable business baseline.

## Exercise 2 — Manufacturing predictive maintenance

Design a telemetry pipeline for rotating equipment.

Address:
- Sensor identity, event time, calibration and asset hierarchy.
- Streaming ingestion, event-time handling and retention.
- Condition indicators, anomaly detection and model evaluation.
- Integration with maintenance work orders.
- Engineer review and safe fallback when telemetry or models are unavailable.

**Deliverable:** Bronze/Silver/Gold design, alert lifecycle and maintenance workflow.

## Exercise 3 — Banking fraud investigation

Create a risk triage architecture using transaction events and customer context.

Discuss:
- Event latency and duplicate processing.
- Feature freshness and model versioning.
- False-positive and false-negative trade-offs.
- Explainability, investigator feedback and access restrictions.
- Auditability and controlled model changes.

Do not design an autonomous system that blocks customers without approved governance and oversight.

## Exercise 4 — Healthcare operational analytics

Design a capacity and resource-planning solution using aggregated operational data.

Include:
- Data minimisation and purpose limitation.
- Role-based access and audit.
- Service-line capacity and demand metrics.
- Data retention and secure sharing.
- Explicit separation between operational planning and clinical diagnosis or treatment.

## Exercise 5 — Energy forecasting

Build a renewable generation forecasting solution across sites.

Include weather, asset telemetry, historical generation and planned outages. Define forecast horizons, error measures, site-level data products and a process for planners to review material deviations.

## Exercise 6 — Logistics visibility

Design an event-driven shipment visibility product.

Include shipment milestones, location events, carrier feeds, ETA prediction, service-class prioritisation, exception workflows and customer communications. Define deduplication and out-of-order event handling.

## Exercise 7 — Cross-industry platform reuse

Identify which capabilities should be shared across industries (identity, ingestion frameworks, catalog, quality, observability, CI/CD, FinOps) and which must remain domain-specific (business semantics, thresholds, regulatory interpretation and workflow decisions).

## Exercise 8 — Value realisation

For one use case, define:
1. Baseline and measurement window.
2. Intervention and adoption assumptions.
3. Leading and lagging indicators.
4. Implementation and recurring costs.
5. Confounding factors and attribution method.
6. Finance/business-owner sign-off.

Calculate net benefit and payback using measured—not assumed—inputs.

## Exercise 9 — Responsible AI and production readiness

Create a checklist for data rights, privacy, security, model evaluation, bias, explainability, human oversight, incident response, rollback and monitoring. Identify which use cases should not use AI.

## Review questions

1. Why do industry solutions need domain-specific semantics on top of a shared platform?
2. How do event time and late data affect manufacturing and logistics use cases?
3. Why should a fraud score be treated as an investigation signal rather than an unquestioned decision?
4. What privacy protections are important for healthcare analytics?
5. How should forecast quality be measured across different energy sites and horizons?
6. Why is integration into operational workflows essential to value realisation?
7. Which metrics prove adoption and realised business benefit?

## Suggested solution guidance

- **Exercise 1:** use conformed product/store dimensions and reconcile stock movement, sales and returns before calculating stock cover.
- **Exercise 2:** retain raw telemetry, validate sensor quality, establish engineer-approved thresholds and link alerts to work-order outcomes.
- **Exercise 3:** use a versioned, monitored model with investigator review, case outcomes and strict access controls.
- **Exercise 4:** prefer aggregated operational measures where possible and keep clinical decision support out of scope unless separately governed.
- **Exercise 5:** report error by horizon, site, season and operating condition; a single aggregate metric can hide weak segments.
- **Exercise 6:** use event identifiers, source sequence/priority and watermarks to manage duplicates and late arrivals.
- **Exercise 7:** standardise platform controls and reusable patterns while preserving domain ownership.
- **Exercise 8:** separate forecast benefit from realised impact and include adoption and operating costs.
- **Exercise 9:** document prohibited uses, human approval, fallback and accountable ownership before release.
