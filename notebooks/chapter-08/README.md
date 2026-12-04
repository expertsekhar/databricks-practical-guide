# Chapter 08 — Databricks Workspaces, Unity Catalog and Data Governance

## Learning objectives
- Understand workspace boundaries and environment separation.
- Navigate the Unity Catalog object hierarchy: metastore, catalog, schema, and securable objects.
- Distinguish managed and external tables and understand external locations.
- Apply least-privilege access through groups, service principals, and grants.
- Understand row filters and column masks for fine-grained access.
- Explore lineage, metadata discovery, and audit evidence.

## Prerequisites
A Databricks workspace attached to a Unity Catalog metastore is recommended. Some examples require catalog/schema creation privileges, ownership, or administrative permissions. Run only the sections authorised in your organisation.

## Notebooks
1. `01_unity_catalog_hierarchy_and_storage.py` — inspect the current context, create a governed catalog/schema where permitted, and compare managed and external table patterns.
2. `02_access_control_row_filters_and_masks.py` — demonstrate grants, least privilege, row filters, and column masks.
3. `03_lineage_discovery_and_audit.py` — discover objects through information schema and review lineage and audit system-table patterns.

## Safety and environment notes
- The notebooks use `gm_ch08` names and illustrative catalog names. Replace placeholders with approved names in a non-production workspace.
- Catalog creation, storage credentials, external locations, grants, row filters, and masks require appropriate privileges.
- External locations and storage credentials are administrative security boundaries. Do not create them with personal cloud credentials or broad bucket permissions.
- System tables, lineage coverage, and available audit fields depend on account configuration, cloud, region, and workspace permissions.
- SQL examples that change grants or security policies are templates. Review with the platform security owner before applying them.
- Unity Catalog is the governance layer; workspace access and workspace-level permissions remain relevant as additional control planes.
