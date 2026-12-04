# Chapter 19 — Databricks Data Sharing, Delta Sharing and Data Marketplace

## Learning objectives
- Explain the Delta Sharing protocol and its provider/recipient model.
- Design data products for secure cross-organization sharing.
- Understand shares, recipients, activation and recipient access.
- Apply least privilege, data minimisation, auditing and lifecycle controls.
- Compare open sharing, Databricks-to-Databricks sharing and marketplace distribution.

## GlobalMart scenario
GlobalMart shares curated product, inventory and aggregated sales data with approved retail partners, suppliers and analytics partners. Each recipient receives only the approved data product. Restricted customer-level data is excluded unless a separately approved purpose and control framework exists.

## Notebook sequence
1. Delta Sharing architecture and provider-side setup.
2. Recipient access, consumption and secure data product design.
3. Data marketplace, governance, monitoring and lifecycle operations.

## Implementation note
Delta Sharing capabilities, SQL syntax, provider/recipient setup and marketplace availability depend on Databricks account configuration, cloud, region, workspace and recipient platform. Run administrative commands only in an authorized environment. Examples use placeholder identifiers and commented deployment templates where configuration is account-specific. Validate current documentation and syntax before production use.

These notebooks are instructional source assets and have not been executed in a live Databricks workspace.
