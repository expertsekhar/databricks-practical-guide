# Databricks notebook source
# MAGIC %md
# MAGIC # Chapter 9.1 — Workflows and Multi-Task Jobs
# MAGIC
# MAGIC A Databricks Workflow coordinates tasks and their dependencies. A task can execute a notebook, Python script/wheel, SQL statement, pipeline or another supported task type. The workflow graph is a directed acyclic graph (DAG): an edge means that one task must reach the configured completion condition before another task can proceed.
# MAGIC
# MAGIC This notebook explains the design and provides an illustrative job-settings payload. It does not create a Job automatically.

# COMMAND ----------

# MAGIC %md
# MAGIC ## 1. GlobalMart pipeline as a DAG
# MAGIC
# MAGIC The simplest reliable sequence is Bronze → Silver → Gold → Quality. In a larger pipeline, independent source ingestions or domain-specific quality checks may run in parallel. Keep dependencies aligned to actual data contracts.

# COMMAND ----------

workflow_design = {
    "workflow_name": "globalmart-daily-lakehouse",
    "tasks": [
        {"task_key": "bronze_ingestion", "depends_on": []},
        {"task_key": "silver_processing", "depends_on": ["bronze_ingestion"]},
        {"task_key": "gold_publishing", "depends_on": ["silver_processing"]},
        {"task_key": "quality_gate", "depends_on": ["gold_publishing"]},
    ],
}
display(workflow_design)

# COMMAND ----------

# MAGIC %md
# MAGIC ## 2. Jobs API settings example
# MAGIC
# MAGIC The following Python dictionary illustrates the shape of a multi-task job definition. Import the notebooks into your workspace and replace the sample paths. Review compute, access mode, notification settings and API version with your platform administrator.
# MAGIC
# MAGIC For production, prefer a controlled deployment mechanism (for example, the Workflows UI, Databricks Asset Bundles, or an approved CI/CD pipeline). Do not embed credentials in this definition.

# COMMAND ----------

job_settings = {
    "name": "globalmart-daily-lakehouse",
    "max_concurrent_runs": 1,
    "tasks": [
        {
            "task_key": "bronze_ingestion",
            "notebook_task": {
                "notebook_path": "/Shared/Databricks-Practical-Guide/chapter-06/01_bronze_ingestion",
                "base_parameters": {"run_date": "{{job.start_time.iso_date}}"},
            },
            "job_cluster_key": "globalmart_job_cluster",
            "max_retries": 2,
            "min_retry_interval_millis": 60000,
            "retry_on_timeout": True,
            "timeout_seconds": 3600,
        },
        {
            "task_key": "silver_processing",
            "depends_on": [{"task_key": "bronze_ingestion"}],
            "notebook_task": {
                "notebook_path": "/Shared/Databricks-Practical-Guide/chapter-06/02_silver_cleansing_and_quality",
                "base_parameters": {"run_date": "{{job.start_time.iso_date}}"},
            },
            "job_cluster_key": "globalmart_job_cluster",
            "max_retries": 2,
            "min_retry_interval_millis": 60000,
            "retry_on_timeout": True,
            "timeout_seconds": 3600,
        },
        {
            "task_key": "gold_publishing",
            "depends_on": [{"task_key": "silver_processing"}],
            "notebook_task": {
                "notebook_path": "/Shared/Databricks-Practical-Guide/chapter-06/03_gold_analytics_and_scd",
                "base_parameters": {"run_date": "{{job.start_time.iso_date}}"},
            },
            "job_cluster_key": "globalmart_job_cluster",
            "max_retries": 1,
            "min_retry_interval_millis": 120000,
            "retry_on_timeout": True,
            "timeout_seconds": 5400,
        },
        {
            "task_key": "quality_gate",
            "depends_on": [{"task_key": "gold_publishing"}],
            "notebook_task": {
                "notebook_path": "/Shared/Databricks-Practical-Guide/chapter-09/03_end_to_end_globalmart_orchestration",
                "base_parameters": {"mode": "quality_only"},
            },
            "job_cluster_key": "globalmart_job_cluster",
            "max_retries": 0,
            "timeout_seconds": 1800,
        },
    ],
    "job_clusters": [
        {
            "job_cluster_key": "globalmart_job_cluster",
            "new_cluster": {
                "spark_version": "<workspace-supported-runtime>",
                "node_type_id": "<cloud-instance-type>",
                "num_workers": 2,
                "data_security_mode": "<workspace-approved-access-mode>",
            },
        }
    ],
    "schedule": {
        "quartz_cron_expression": "0 0 2 * * ?",
        "timezone_id": "Asia/Kolkata",
        "pause_status": "PAUSED",
    },
    "email_notifications": {
        "on_failure": ["data-platform-oncall@example.com"],
        "no_alert_for_skipped_runs": True,
    },
}
display(job_settings)

# COMMAND ----------

# MAGIC %md
# MAGIC **Important:** The schedule is deliberately paused in this example. Replace the placeholder email and compute values, confirm the workspace's supported cluster configuration, and explicitly enable the schedule only after validating the workflow. The email address above is a placeholder, not a real recipient.

# COMMAND ----------

# MAGIC %md
# MAGIC ## 3. Task types and selection
# MAGIC
# MAGIC | Task type | Good fit |
# MAGIC |---|---|
# MAGIC | Notebook | Data engineering logic, exploration and parameterised transformations |
# MAGIC | Python script or wheel | Reusable application code, packaging and unit-tested business logic |
# MAGIC | SQL | SQL transformations, statements and warehouse-oriented tasks |
# MAGIC | Pipeline | Managed declarative ETL pipelines |
# MAGIC | Condition | Branching based on a value or expression |
# MAGIC | For each | Repeating a task over a controlled collection |
# MAGIC
# MAGIC Choose the smallest task boundary that provides independent ownership, observability and retry semantics. Avoid splitting every trivial statement into its own task.

# COMMAND ----------

# MAGIC %md
# MAGIC ## 4. Dependency and failure semantics
# MAGIC
# MAGIC - A task with `depends_on` waits for its upstream task(s).
# MAGIC - The default success dependency is appropriate for most data pipelines.
# MAGIC - Conditional tasks and `run_if` options can support controlled branching; validate supported values and behaviour in the workspace/API version you use.
# MAGIC - A skipped task is not the same as a successful data publication.
# MAGIC - A downstream task should validate its input contract rather than assume that an upstream task produced complete data.
# MAGIC
# MAGIC A DAG controls execution order. It does not provide a transaction spanning all tasks.

# COMMAND ----------

# MAGIC %md
# MAGIC ## 5. Compute strategy
# MAGIC
# MAGIC A shared job cluster can reduce startup overhead across tasks in the same job run, while task-level compute can isolate resource profiles. Serverless compute may simplify operations where available and suitable. Evaluate:
# MAGIC
# MAGIC 1. Startup latency versus workload duration.
# MAGIC 2. Runtime compatibility and library requirements.
# MAGIC 3. Unity Catalog and access-mode requirements.
# MAGIC 4. Autoscaling, worker sizing and cost controls.
# MAGIC 5. Isolation requirements between teams or trust boundaries.
# MAGIC
# MAGIC Avoid hard-coding a cloud instance type or runtime without checking regional availability and workspace policy.

# COMMAND ----------

# MAGIC %md
# MAGIC ## 6. Design review checklist
# MAGIC
# MAGIC - [ ] Each task has one clear responsibility and owner.
# MAGIC - [ ] Dependencies represent real data dependencies.
# MAGIC - [ ] Every task has an appropriate timeout.
# MAGIC - [ ] Retry counts match the failure type and task idempotency.
# MAGIC - [ ] Concurrent runs are limited where shared state requires it.
# MAGIC - [ ] Parameters are explicit and environment-neutral.
# MAGIC - [ ] Notifications reach an owned operational destination.
# MAGIC - [ ] Compute configuration is policy-compliant.
# MAGIC - [ ] The workflow can be safely rerun after partial failure.
