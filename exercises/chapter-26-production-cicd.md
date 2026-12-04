# Chapter 26 Exercises — Production Engineering and CI/CD

## Exercise 1 — Refactor a notebook into a testable project
GlobalMart has a notebook that validates orders, normalises status values and calculates rejected-record rates.

1. Extract pure business rules into `src/globalmart/quality.py`.
2. Define explicit input/output contracts and document invalid-record behaviour.
3. Add pytest unit tests for valid rows, missing identifiers, negative totals, invalid statuses, nulls and decimal precision.
4. Add a Spark-level test for schema preservation and deterministic output.
5. Explain which checks belong in unit tests and which require a Databricks integration environment.

**Deliverable:** reusable module, unit tests and a short test strategy.

## Exercise 2 — Design a Declarative Automation Bundle
Create a project with:
- a bundle named `globalmart-lakehouse`;
- one Lakeflow Job with a validation task;
- dev, staging and prod targets;
- catalog/schema variables;
- a dedicated workspace root path;
- least-privilege permissions.

Run `databricks bundle validate --target dev` and document all environment-specific values that must be supplied.

**Questions**
1. Which resources belong in the bundle and which belong in Terraform?
2. How do deployment modes affect resource naming and lifecycle?
3. What happens if an existing workspace resource is deployed without being bound to the bundle?
4. How will you prevent a developer from accidentally deploying to production?

## Exercise 3 — Build a GitHub Actions release pipeline
Create two workflows:
1. Pull-request workflow for linting, unit tests and secret scanning.
2. Deployment workflow that validates and deploys the bundle to staging using OIDC.

Configure a separate production GitHub Environment with required reviewers. Promote the same reviewed commit after staging smoke tests pass.

**Deliverable:** workflow YAML, environment configuration notes and a deployment runbook.

## Exercise 4 — Define production release gates
For a GlobalMart customer-order pipeline, define measurable release gates for:
- schema compatibility;
- unit and integration test coverage;
- data quality and freshness;
- access-control regression;
- performance and cost regression;
- rollback readiness.

For each gate, identify the owner, evidence, threshold and action on failure.

## Exercise 5 — Plan a safe rollback
A production release changes a Silver table schema and updates a Lakeflow Job. The new job begins failing after deployment.

Write a rollback/forward-fix plan that addresses:
- code and bundle version;
- schema compatibility and downstream consumers;
- checkpoint and replay implications;
- data already written;
- idempotency and duplicate prevention;
- approval, communication and audit evidence.

Explain why reverting the Git commit alone may not restore the previous data state.

## Exercise 6 — Security review
Review a proposed CI/CD design that uses a developer's personal access token stored as a repository secret and grants the principal broad workspace-admin and catalog-owner permissions.

1. Identify the risks.
2. Redesign authentication using workload identity federation where supported.
3. Define minimum permissions for deployment and runtime identities.
4. Separate untrusted pull-request validation from privileged deployment jobs.
5. Define secret scanning and credential-rotation procedures.

## Review prompts
- Why should code validation be separated from production deployment?
- What is the difference between source control, deployment automation and infrastructure provisioning?
- How do bundle deployment targets reduce environment drift?
- Why is OIDC preferable to a long-lived client secret in a supported CI/CD setup?
- What evidence should be retained to make a release auditable?
- Which changes require forward-fix rather than rollback?

## Suggested acceptance criteria
A strong implementation has repeatable local tests, a validated bundle, isolated targets, least-privilege identities, explicit approval gates, a smoke test, traceability to an immutable commit and a documented recovery plan.
