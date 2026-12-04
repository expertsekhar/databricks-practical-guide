# Chapter 18 — Databricks AI Governance, Security and Responsible AI

## Learning objectives
- Establish an enterprise governance operating model for data, analytics, ML and generative AI.
- Apply Unity Catalog permissions and data classification to lakehouse assets.
- Design privacy controls for sensitive data, retention, deletion and approved model use.
- Govern model and agent lifecycle, evaluation, deployment and ongoing monitoring.
- Assess AI risks including prompt injection, data leakage, hallucination, bias and excessive agency.
- Build audit, incident response and evidence-management practices.

## GlobalMart scenario
GlobalMart operates a shared lakehouse and customer-facing AI assistants. Data products have owners and classifications. Model and agent releases require documented purpose, approved data, evaluation evidence, security review and operational ownership. High-impact actions require human authorization.

## Notebook sequence
1. Data governance and access controls.
2. AI risk, privacy and responsible AI.
3. Audit, monitoring and governance operations.

## Important implementation note
Databricks features, system tables, row filters, column masks, audit logs and AI governance capabilities vary by cloud, region, account configuration and runtime. Validate current platform support and organizational policy before deployment. Permission-changing examples are templates requiring security review.

This chapter is an engineering governance guide, not legal advice or a claim of regulatory compliance. Map controls to applicable laws, contracts and internal policies with qualified privacy, legal and security stakeholders. The notebooks are committed source assets and have not been executed in a live workspace.
