# Databricks notebook source
# MAGIC %md
# MAGIC # Chapter 26.2 — Declarative Automation Bundles
# MAGIC
# MAGIC Declarative Automation Bundles (formerly Databricks Asset Bundles) define
# MAGIC project source files and Databricks resources as a deployable unit.
# MAGIC The CLI command remains `databricks bundle`; the product rename is non-breaking.

# COMMAND ----------
# MAGIC %md
# MAGIC ## 1. What belongs in a bundle?
# MAGIC - Python source, notebooks and supporting files
# MAGIC - Lakeflow Jobs and pipeline resource definitions
# MAGIC - Environment targets, variables and workspace paths
# MAGIC - Permissions and deployment metadata
# MAGIC
# MAGIC Foundational cloud networking and workspace provisioning are commonly
# MAGIC managed separately with Terraform or cloud-native infrastructure as code.

# COMMAND ----------
# MAGIC %md
# MAGIC ## 2. Example databricks.yml
# MAGIC Save as databricks.yml at the project root. Replace workspace paths,
# MAGIC catalog/schema names and resource references for the target environment.

# COMMAND ----------
bundle_yaml = r"""
bundle:
  name: globalmart-lakehouse
include:
  - resources/*.yml
variables:
  catalog:
    description: Unity Catalog catalog for this deployment
    default: main
  schema:
    description: GlobalMart schema
    default: globalmart_dev
workspace:
  root_path: /Workspace/Users/${workspace.current_user.userName}/.bundle/${bundle.name}/${bundle.target}
targets:
  dev:
    default: true
    mode: development
    variables:
      catalog: main
      schema: globalmart_dev
  staging:
    mode: production
    variables:
      catalog: main
      schema: globalmart_staging
  prod:
    mode: production
    variables:
      catalog: main
      schema: globalmart_prod
"""
print(bundle_yaml)

# COMMAND ----------
# MAGIC %md
# MAGIC ## 3. Example Lakeflow Job resource
# MAGIC Save as resources/globalmart_job.yml. Resource schemas evolve; validate
# MAGIC this template with the Databricks CLI version installed for deployment.

# COMMAND ----------
job_yaml = r"""
resources:
  jobs:
    globalmart_quality_job:
      name: globalmart-quality-${bundle.target}
      max_concurrent_runs: 1
      tasks:
        - task_key: validate_orders
          notebook_task:
            notebook_path: ../notebooks/quality_check
            base_parameters:
              catalog: ${var.catalog}
              schema: ${var.schema}
          job_cluster_key: quality_cluster
      job_clusters:
        - job_cluster_key: quality_cluster
          new_cluster:
            spark_version: "<supported-runtime-version>"
            node_type_id: "<cloud-instance-type>"
            num_workers: 2
"""
print(job_yaml)

# COMMAND ----------
# MAGIC %md
# MAGIC ## 4. Bundle lifecycle
# MAGIC Run these commands from a terminal in the bundle project directory.

# COMMAND ----------
commands = [
    "databricks --version",
    "databricks bundle validate --target dev",
    "databricks bundle deploy --target dev",
    "databricks bundle summary --target dev",
    "databricks bundle run globalmart_quality_job --target dev",
]
for command in commands:
    print(command)

# COMMAND ----------
# MAGIC %md
# MAGIC ## 5. Environment isolation and release gates
# MAGIC Development mode supports iterative work. Production mode is intended for
# MAGIC stable shared deployments. Use separate catalogs/schemas, workspace
# MAGIC permissions and data policies for each environment. Promote a reviewed
# MAGIC commit rather than editing production objects manually.
# MAGIC
# MAGIC Recommended sequence:
# MAGIC 1. Lint and unit-test source code.
# MAGIC 2. Validate bundle configuration.
# MAGIC 3. Deploy to an isolated development target.
# MAGIC 4. Run integration tests against isolated resources.
# MAGIC 5. Obtain staging and production approvals.
# MAGIC 6. Deploy the reviewed commit and verify deployed resources.

# COMMAND ----------
# MAGIC %md
# MAGIC ## 6. Authentication and least privilege
# MAGIC Prefer a service principal with workload identity federation (OIDC) where
# MAGIC supported. Grant only required workspace and Unity Catalog privileges.
# MAGIC Avoid long-lived personal access tokens. Bundle YAML and referenced source
# MAGIC code are executable configuration and require review.

# COMMAND ----------
# MAGIC %md
# MAGIC ## 7. Resource ownership and drift
# MAGIC Establish one clear owner for each deployed resource. When importing an
# MAGIC existing resource, generate its configuration and bind it to the bundle
# MAGIC before deploying. Unbound configuration can create a duplicate resource.
# MAGIC Test migrations in development first.

# COMMAND ----------
# MAGIC %md
# MAGIC ## 8. Post-deployment validation
# MAGIC - Bundle validation and deployment status
# MAGIC - Job/pipeline resource names, targets and permissions
# MAGIC - Task parameters and referenced source paths
# MAGIC - Controlled smoke run and expected outputs
# MAGIC - Run logs, lineage and cost attribution
# MAGIC - Deployed commit SHA and release record
