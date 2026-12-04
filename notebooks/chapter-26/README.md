# Chapter 26 — Production Engineering, CI/CD and Declarative Automation Bundles

## Learning objectives
- Organise a Databricks project for source control, code review and repeatable releases.
- Distinguish application code, workspace resources and cloud infrastructure responsibilities.
- Define jobs, pipelines, permissions and environment-specific settings as code.
- Use Declarative Automation Bundles (formerly Databricks Asset Bundles) to validate, deploy and run a project.
- Design GitHub Actions workflows with isolated development, staging and production targets.
- Authenticate CI/CD workloads using service principals and workload identity federation.
- Test transformations and deployment contracts before production release.
- Implement approval gates, release traceability, rollback planning and operational controls.

## GlobalMart scenario
GlobalMart has several Databricks workloads maintained by different engineers. Manual workspace edits have caused configuration drift, inconsistent environments and difficult releases. This chapter introduces a source-controlled project with a Lakeflow Job, environment-specific configuration, automated tests and a controlled promotion path.

## Repository contents
| File | Purpose |
|---|---|
| `01_project_structure_and_test_strategy.py` | Project layout, testable transformations and quality contracts |
| `02_declarative_automation_bundles.py` | Bundle configuration, resources, variables, targets and CLI lifecycle |
| `03_github_actions_release_pipeline.py` | CI/CD workflow, OIDC, approvals, verification and rollback |
| `../../architecture/diagrams/chapter-26-cicd-release-lifecycle.mmd` | Engineering and release lifecycle |
| `../../architecture/diagrams/chapter-26-environment-promotion.mmd` | Environment promotion and control gates |
| `../../exercises/chapter-26-production-cicd.md` | Hands-on exercises and review prompts |

## Recommended project layout
```text
globalmart-lakehouse/
├── databricks.yml
├── resources/globalmart_job.yml
├── src/globalmart/transforms.py
├── tests/unit/
├── tests/integration/
├── notebooks/
└── .github/workflows/
    ├── pull-request.yml
    └── deploy.yml
```

## Platform terminology and version notes
Databricks renamed **Databricks Asset Bundles** to **Declarative Automation Bundles**. The rename is non-breaking: the CLI command remains `databricks bundle`, and existing configuration remains valid. Bundles package source files and Databricks resources such as Lakeflow Jobs and pipelines. Use Terraform or cloud-native infrastructure-as-code tools for foundational cloud infrastructure where appropriate.

## Security requirements
- Prefer workload identity federation (OIDC) for GitHub Actions where supported.
- Use a dedicated service principal with least-privilege workspace and catalog permissions.
- Keep production deployment behind environment protection rules and human approval.
- Never commit tokens, client secrets, cloud credentials or production data.
- Separate dev, staging and production catalogs/schemas and use explicit deployment targets.
- Review bundle YAML and referenced code as executable configuration.

## Execution and validation
These examples are source assets and templates, not a live deployment. A working release requires a configured Databricks workspace, supported CLI, service principal, OIDC federation policy, GitHub environment variables/secrets and workspace-specific permissions. Validate commands against the installed CLI and workspace configuration.

Run portable unit tests locally where possible. Run integration tests only in an isolated non-production workspace. No live Databricks deployment or GitHub Actions workflow execution is claimed for this chapter.
