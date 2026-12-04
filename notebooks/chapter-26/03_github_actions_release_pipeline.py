# Databricks notebook source
# MAGIC %md
# MAGIC # Chapter 26.3 — GitHub Actions Release Pipeline
# MAGIC
# MAGIC This notebook develops a GitHub-based delivery pipeline for GlobalMart:
# MAGIC code review, automated tests, bundle validation, environment promotion,
# MAGIC OIDC authentication and post-deployment checks.

# COMMAND ----------
release_stages = [
    ("Pull request", "Review source, YAML, permissions and data contracts"),
    ("Quality checks", "Lint, unit tests, static checks and secret scanning"),
    ("Bundle validation", "Validate target-specific resource configuration"),
    ("Development deploy", "Deploy to isolated development resources"),
    ("Integration tests", "Verify tables, permissions, jobs and outputs"),
    ("Staging approval", "Promote the same reviewed commit to staging"),
    ("Production approval", "Require authorised reviewer and controlled window"),
    ("Production deploy", "Deploy with least-privilege service principal"),
    ("Smoke test", "Verify resources and a safe execution"),
    ("Observe", "Monitor failures, quality, latency, cost and business outcomes"),
]
for index, (stage, detail) in enumerate(release_stages, start=1):
    print(f"{index:02d}. {stage}: {detail}")

# COMMAND ----------
# MAGIC %md
# MAGIC ## 1. Pull-request workflow
# MAGIC Save as .github/workflows/pull-request.yml. Keep pull-request checks
# MAGIC credential-free whenever possible. Do not expose secrets to untrusted forks.

# COMMAND ----------
pull_request_workflow = r"""
name: Validate GlobalMart project
on:
  pull_request:
    branches: [main]
permissions:
  contents: read
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.11"
      - name: Install test dependencies
        run: python -m pip install --upgrade pip pytest ruff
      - name: Lint
        run: ruff check src tests
      - name: Unit tests
        run: pytest -q tests/unit
"""
print(pull_request_workflow)

# COMMAND ----------
# MAGIC %md
# MAGIC ## 2. Staging deployment with OIDC
# MAGIC Save as .github/workflows/deploy.yml. Before enabling:
# MAGIC - create a Databricks service principal;
# MAGIC - configure workload identity federation for GitHub;
# MAGIC - configure the GitHub staging environment;
# MAGIC - define DATABRICKS_HOST, DATABRICKS_CLIENT_ID and environment variables;
# MAGIC - grant the principal only required workspace/catalog privileges.
# MAGIC
# MAGIC Verify the action version and federation policy against current platform docs.

# COMMAND ----------
deploy_workflow = r"""
name: Deploy GlobalMart bundle
on:
  workflow_dispatch:
  push:
    branches: [main]
permissions:
  id-token: write
  contents: read
jobs:
  deploy-staging:
    runs-on: ubuntu-latest
    environment: staging
    env:
      DATABRICKS_AUTH_TYPE: github-oidc
      DATABRICKS_HOST: ${{ vars.DATABRICKS_HOST }}
      DATABRICKS_CLIENT_ID: ${{ vars.DATABRICKS_CLIENT_ID }}
      DATABRICKS_BUNDLE_TARGET: staging
      BUNDLE_VAR_catalog: ${{ vars.CATALOG }}
      BUNDLE_VAR_schema: ${{ vars.SCHEMA }}
    steps:
      - uses: actions/checkout@v4
      - name: Install Databricks CLI
        uses: databricks/setup-cli@main
      - name: Validate bundle
        run: databricks bundle validate --target staging
      - name: Deploy bundle
        run: databricks bundle deploy --target staging
      - name: Run smoke workflow
        run: databricks bundle run globalmart_quality_job --target staging
"""
print(deploy_workflow)

# COMMAND ----------
# MAGIC %md
# MAGIC ## 3. Production approval gate
# MAGIC Configure a separate GitHub Environment named production with required
# MAGIC reviewers. A production job should depend on staging success and use
# MAGIC environment: production. Approval rules are configured in GitHub settings.

# COMMAND ----------
production_job = r"""
  deploy-production:
    needs: deploy-staging
    runs-on: ubuntu-latest
    environment: production
    env:
      DATABRICKS_AUTH_TYPE: github-oidc
      DATABRICKS_HOST: ${{ vars.DATABRICKS_HOST }}
      DATABRICKS_CLIENT_ID: ${{ vars.DATABRICKS_CLIENT_ID }}
      DATABRICKS_BUNDLE_TARGET: prod
      BUNDLE_VAR_catalog: ${{ vars.CATALOG }}
      BUNDLE_VAR_schema: ${{ vars.SCHEMA }}
    steps:
      - uses: actions/checkout@v4
      - uses: databricks/setup-cli@main
      - run: databricks bundle validate --target prod
      - run: databricks bundle deploy --target prod
      - run: databricks bundle run globalmart_quality_job --target prod
"""
print(production_job)

# COMMAND ----------
# MAGIC %md
# MAGIC ## 4. Release identity and traceability
# MAGIC Record the Git commit SHA, pull request, workflow URL, actor, bundle target,
# MAGIC deployment timestamp, CLI/runtime versions, resources changed, smoke-test
# MAGIC result, approver and any rollback/incident reference.

# COMMAND ----------
# MAGIC %md
# MAGIC ## 5. Rollback strategy
# MAGIC Prefer a forward fix for data/schema changes when rollback could lose
# MAGIC committed data. For code/configuration, redeploy a known-good commit after
# MAGIC checking compatibility. For stateful pipelines define checkpoint reuse,
# MAGIC schema compatibility, table restore/replay, idempotency and approval.
# MAGIC Reverting Git does not reverse data mutations or external side effects.

# COMMAND ----------
# MAGIC %md
# MAGIC ## 6. Post-deployment smoke tests
# MAGIC - Expected job exists and is enabled.
# MAGIC - Runtime identity can read required tables.
# MAGIC - A bounded test run completes with expected outputs.
# MAGIC - Freshness, row-count and rejected-record checks pass.
# MAGIC - Serving endpoints (if included) are healthy.
# MAGIC
# MAGIC Avoid writes to business tables unless the test is idempotent and isolated.

# COMMAND ----------
# MAGIC %md
# MAGIC ## 7. Production release checklist
# MAGIC - [ ] Pull request reviewed and linked to a change record.
# MAGIC - [ ] Unit tests, lint and security checks passed.
# MAGIC - [ ] Bundle validated for the intended target.
# MAGIC - [ ] Service principal has least-privilege permissions.
# MAGIC - [ ] Staging integration and smoke tests passed.
# MAGIC - [ ] Production approval obtained.
# MAGIC - [ ] Deployment is tied to an immutable commit SHA.
# MAGIC - [ ] Post-deployment checks and monitoring are active.
# MAGIC - [ ] Rollback/forward-fix plan and owner are documented.
