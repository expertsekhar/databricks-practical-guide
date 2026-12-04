# Chapter 19 Exercises — Delta Sharing and Data Marketplace

Use GlobalMart as the data provider and two approved partner organizations as recipients.

## Exercise 1 — Sharing architecture
Draw provider, recipient, Unity Catalog metastore, share, recipient activation and consumer analytics components. Compare Databricks-to-Databricks sharing with open Delta Sharing.

## Exercise 2 — Data product design
Define a partner-ready daily sales product. Specify purpose, owner, classification, schema, freshness, quality rules, permitted use, retention, support and change policy. Explain why customer-level identifiers are excluded.

## Exercise 3 — Provider setup
Prepare a deployment plan for catalog/schema/table creation, share creation, adding data assets, recipient registration and recipient assignment. Identify required privileges and approval gates. Validate SQL against current platform documentation before execution.

## Exercise 4 — Recipient onboarding
Create an onboarding checklist covering identity verification, sharing mode, activation profile handling, recipient-side access grants, secure secret storage, user training and periodic access review.

## Exercise 5 — Contract and quality
Define schema compatibility rules and quality checks for completeness, uniqueness, freshness and valid values. Design a notification and versioning policy for breaking changes.

## Exercise 6 — Data marketplace
Design a catalogue listing with business description, schema, sample, classification, owner, permitted purpose, service level, quality score and request process. Explain how discovery differs from authorization.

## Exercise 7 — Security and privacy
Threat-model leaked recipient credentials, over-broad shares, accidental personal data exposure, compromised partner identities and unauthorized downstream copies. Define preventive, detective and corrective controls.

## Exercise 8 — Lifecycle and incident response
Design the process to suspend a recipient, revoke access, rotate credentials, preserve audit evidence, identify downstream copies and close contractual obligations.

## Exercise 9 — Business value
Estimate the operational benefits of replacing recurring file transfers with governed data products. Include onboarding lead time, reconciliation effort, freshness, support cost and audit effort.

## Suggested solutions and discussion points
- Share only curated assets that have a clear owner, purpose and contract.
- Discovery in a marketplace is not equivalent to entitlement.
- Open sharing credentials are secrets; protect, rotate and revoke them.
- Recipients remain responsible for access controls and downstream use.
- Plan for schema evolution, quality incidents, termination and data deletion obligations.
- Revalidate platform-specific syntax, supported asset types and sharing modes before deployment.
