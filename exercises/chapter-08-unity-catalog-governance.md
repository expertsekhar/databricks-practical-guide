# Chapter 08 — Unity Catalog and Governance Exercises

## Exercise 1 — Design the namespace
Design a Unity Catalog namespace for GlobalMart. Include:
1. Development, test, and production boundaries.
2. Catalogs for business domains such as sales, supply chain, and finance.
3. Schemas for Bronze, Silver, and Gold data products.
4. Workspace-to-catalog access boundaries.
5. Ownership and naming standards.

Explain which concerns belong in catalogs, schemas, workspaces, and deployment controls.

## Exercise 2 — Managed and external storage
1. Compare managed and external tables.
2. Identify when an external table is justified.
3. Design a scoped storage credential and external location strategy for an AWS environment.
4. Explain why cloud credentials must not be embedded in notebooks.
5. Describe the role of volumes for governed non-tabular files.

## Exercise 3 — Least-privilege access
Create an access matrix for data engineers, analysts, data stewards, and pipeline service principals. Specify:
- Required USE CATALOG and USE SCHEMA privileges.
- SELECT and MODIFY permissions.
- Ownership responsibilities.
- Separation of human and workload identities.
- Periodic access-review controls.

## Exercise 4 — Fine-grained controls
1. Design a row filter for regional analysts.
2. Design a column mask for a sensitive customer attribute.
3. Define an approved group that can bypass the restriction.
4. Test both positive and negative access cases.
5. Explain how policy changes are reviewed, deployed, and audited.

## Exercise 5 — Discovery, lineage, and audit
1. Query information_schema to inventory tables and columns.
2. Identify tables without descriptions or ownership metadata.
3. Explore table lineage for a critical Gold data product.
4. Review relevant audit events.
5. Design a monthly governance scorecard.

## Extension challenge — GlobalMart governance blueprint
Produce a governance design containing:
- Workspace and environment strategy.
- Unity Catalog metastore and namespace design.
- Storage credentials and external locations.
- Group and service-principal model.
- Table, volume, function, and model privileges.
- Row filters and column masks.
- Lineage, audit, retention, and access-review processes.
- Ownership and operational responsibilities.

Do not apply policy changes to production without an approved change process and tested rollback plan.
