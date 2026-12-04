# Chapter 29 Exercises — Disaster Recovery, High Availability and Business Continuity

Use GlobalMart as the reference enterprise. Treat every RPO/RTO value below as a design input to be negotiated with business owners, not a platform guarantee.

## Exercise 1 — Business impact analysis

Classify order ingestion, inventory, sales reporting, finance reporting, model inference and experimentation into recovery tiers.

For each workload document:
- Business owner and downstream consumers.
- Maximum tolerable downtime.
- Maximum tolerable data loss.
- Legal, contractual or operational dependencies.
- Manual workaround and maximum period it can operate.

**Deliverable:** approved workload tiering and RPO/RTO matrix.

## Exercise 2 — HA versus DR

Draw a failure-domain diagram showing a process failure, compute failure, availability-zone failure, regional outage and data corruption.

Explain which are addressed by:
- Automatic service resilience.
- Multi-zone architecture.
- Cross-region DR.
- Backup and point-in-time recovery.
- Business continuity procedures.

## Exercise 3 — Managed DR scope assessment

Using current Databricks documentation, build a matrix for Unity Catalog metadata, managed table data, external storage, notebooks, jobs, clusters, SQL warehouses, secrets, Git folders, pipelines, identity, network and BI clients.

For each item state whether it is replicated, separately configured, excluded or requires confirmation. Identify feature gates, previews, regional limitations and failover-state behaviours.

## Exercise 4 — Customer-managed active-passive design

Assume Managed DR is unavailable. Design a secondary workspace and regional data strategy using infrastructure as code, CI/CD, cloud-native storage replication, table replication, identity synchronisation and source replay.

**Deliverable:** architecture diagram, replication schedule, ownership matrix and recovery runbook.

## Exercise 5 — RPO/RTO calculation

A critical ingestion workload has a 15-minute RPO and 60-minute RTO. The last confirmed recoverable event is 11 minutes before the outage. The service is restored 52 minutes after incident declaration.

1. Did the exercise meet the RPO and RTO?
2. Which timestamps and evidence are required to make the calculation defensible?
3. What if the replicated files exist but the Delta transaction state is inconsistent?

## Exercise 6 — Failover rehearsal

Run a tabletop exercise for a regional outage. Sequence incident declaration, write fencing, replication verification, promotion, smoke tests, source replay, consumer switch and communications.

**Deliverable:** timestamped exercise log and evidence pack.

## Exercise 7 — Failback and split-brain prevention

Explain why failback is not simply reversing replication. Design a sequence that prevents two active writers, validates convergence and controls the direction of replication.

## Exercise 8 — Backup and ransomware resilience

Design an immutable or separately administered backup strategy. Include retention, encryption, recovery credentials, restore testing, deletion protection and data-integrity verification.

## Review questions

1. How do RPO and RTO differ?
2. Why is cross-region replication not a substitute for backup?
3. What is the operational risk of split-brain writes?
4. Why must source systems, identity, secrets, networking and BI tools be included in DR?
5. What are the trade-offs among backup-and-restore, active-passive and active-active?
6. Why should DR tests include real workload validation and business reconciliation?
7. What is the difference between failover and failback?

## Suggested solution guidance

- **Exercise 1:** prioritise by business impact and dependency chain, not by technical convenience.
- **Exercise 2:** separate zone resilience from regional recovery; corruption requires a clean restore point, not merely a replica.
- **Exercise 3:** use the current managed DR scope matrix and confirm all exclusions with the account team.
- **Exercise 4:** deploy code/configuration with IaC/CI-CD, replicate data with supported cloud/Delta mechanisms, and rehearse the exact recovery sequence.
- **Exercise 5:** compare the outage-to-last-recoverable-event interval with the agreed RPO; compare declaration-to-service-restored with RTO. A file copy alone does not prove a consistent Delta table.
- **Exercise 6:** capture role assignments, timestamps, decisions, evidence and stakeholder updates.
- **Exercise 7:** fence the old writer, confirm replication convergence, then promote exactly one region.
- **Exercise 8:** ensure backup administration and credentials are isolated from production compromise.
