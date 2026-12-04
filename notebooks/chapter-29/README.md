# Chapter 29 — Databricks Disaster Recovery, High Availability and Business Continuity

This chapter designs a recoverable GlobalMart lakehouse across cloud availability zones and regions. It distinguishes high availability (HA) from disaster recovery (DR), translates business requirements into RPO/RTO targets, compares managed and customer-built replication patterns, and rehearses controlled failover and failback.

## Learning objectives

- Distinguish zone-level HA, regional DR, backup/restore and business continuity.
- Define Recovery Point Objective (RPO), Recovery Time Objective (RTO), recovery tiers and workload priorities.
- Understand Databricks Managed Disaster Recovery (where enabled) and its replication scope.
- Design a customer-managed active-passive pattern for assets outside managed DR scope.
- Plan replication for cloud object storage, source systems, Unity Catalog, workspace assets, identities, secrets, networking and downstream consumers.
- Execute a controlled failover, validate recovered services and plan failback without split-brain writes.

## GlobalMart scenario

GlobalMart operates sales ingestion, inventory streaming, Delta Lake Bronze/Silver/Gold products, SQL dashboards, ML inference and AI applications. A regional outage must not cause uncontrolled duplicate processing, inconsistent writes or an unsafe return to the primary region.

## Notebooks

1. **DR strategy and business requirements** — calculate recovery targets, rank workloads and choose an architecture.
2. **Replication and recovery readiness** — inventory platform dependencies, inspect replication status and prepare a recovery validation plan.
3. **Failover, failback and continuity exercise** — simulate a regional outage, control write ownership and verify business recovery.

## Key design distinctions

- **HA:** withstands component or availability-zone failures within a region.
- **DR:** restores service after a larger disruption, typically using a secondary region.
- **Backup:** preserves recoverable historical copies; replication alone can propagate corruption or deletion.
- **Business continuity:** includes people, communications, suppliers, operating procedures and customer-facing processes—not only infrastructure.

## Managed DR and DIY scope

Databricks documentation recommends Managed Disaster Recovery for supported cross-region AWS/Azure deployments. It is a gated capability and requires account enablement and qualifying workspace prerequisites. Confirm availability, feature scope, regional support and commercial requirements with Databricks before designing around it.

Managed DR can replicate selected Unity Catalog metadata/managed table data and workspace assets. It does **not** create or replicate the cloud storage foundation for you. Some assets and services have exclusions or preview status; jobs and compute resources also have failover-state behaviours that must be planned.

Use a customer-managed design for unsupported assets, cross-cloud or active-active requirements, or where the managed capability is unavailable. Common building blocks include infrastructure as code, CI/CD, cloud-native storage replication, Delta table copy/clone strategies, identity synchronisation and tested runbooks.

## Important implementation notes

- RPO/RTO figures in the notebooks are illustrative planning inputs, not Databricks service guarantees.
- A replicated secondary is not automatically production-ready: validate credentials, network routes, quotas, external locations, integrations, source access and downstream endpoints.
- Prevent split-brain by fencing or disabling writes in the old primary before promoting the secondary.
- Replication is not backup. Retain immutable or separately protected backups for deletion, corruption and ransomware scenarios.
- Notebooks are committed teaching assets and have not been executed in a live Databricks workspace.

## Further reading

- [Databricks disaster recovery](https://docs.databricks.com/aws/en/admin/disaster-recovery)
- [Managed disaster recovery](https://docs.databricks.com/aws/en/admin/managed-disaster-recovery)
- [Set up managed disaster recovery](https://docs.databricks.com/aws/en/admin/managed-disaster-recovery/set-up-managed-dr)
- [Unity Catalog multi-region architecture](https://docs.databricks.com/aws/en/lakehouse-architecture/deployment-guide/unity-catalog)
- [Reliability best practices](https://docs.databricks.com/aws/en/lakehouse-architecture/reliability/best-practices)
