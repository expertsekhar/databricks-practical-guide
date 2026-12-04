# Chapter 18 Exercises — AI Governance, Security and Responsible AI

Use the GlobalMart lakehouse and AI assistant as the case study. Align the exercise with your organization's approved policy and applicable requirements.

## Exercise 1 — Data classification and ownership
Create a data inventory for customer, order, product, payment and sales data. Define classification, owner, steward, purpose, retention, lineage and access criteria. Explain how classification affects development, testing and production use.

## Exercise 2 — Unity Catalog access design
Design group-based permissions for analysts, data engineers, ML engineers, support agents and platform administrators. Include catalog/schema/table privileges, service principals, workspace bindings, row filters and column masks. Test both allowed and denied access paths.

## Exercise 3 — AI use-case inventory
Register at least five AI use cases. For each, record purpose, users affected, decision type, data categories, model/provider, business owner, autonomy, impact, reversibility, human oversight and lifecycle status.

## Exercise 4 — Risk assessment
Create a documented risk assessment method. Evaluate privacy, security, fairness, reliability, transparency, misuse, third-party dependency and operational risks. Define risk acceptance authority and reassessment triggers.

## Exercise 5 — Privacy by design
Design controls for data minimisation, masking, retention, deletion, access/correction requests, development data, evaluation datasets and external model providers. Document the review needed before sending data to a third-party endpoint.

## Exercise 6 — Prompt injection and agent security
Threat-model the GlobalMart RAG assistant and support agent. Test malicious instructions in user prompts and retrieved documents, unauthorized tool requests, data exfiltration attempts and tool-result manipulation. Demonstrate that authorization is enforced outside the model.

## Exercise 7 — Model and agent release gate
Define mandatory evidence before release: approved purpose, data provenance, permissions, evaluation results, safety tests, model card, limitations, monitoring, rollback, human oversight and accountable owner.

## Exercise 8 — Audit and incident response
Create an incident playbook for accidental disclosure of restricted customer data by an AI assistant. Include containment, evidence preservation, impact assessment, stakeholder escalation, notification assessment, remediation and lessons learned.

## Exercise 9 — Governance dashboard
Design a management dashboard for inventory coverage, risk assessment coverage, access review completion, evaluation pass rate, open findings, incidents, evidence completeness and overdue remediation.

## Suggested solutions and discussion points
- Governance is shared across business owners, data stewards, platform teams, security, privacy, legal and AI product owners.
- Unity Catalog permissions should follow least privilege and be tested with negative cases.
- Model output is not a source of authority; tool and data authorization must be enforced independently.
- Risk scoring is a screening aid and should not be presented as a legal classification.
- Keep a traceable evidence register with accountable owners and review dates.
- Reassess on material changes to model, data, purpose, autonomy, vendor or deployment context.
