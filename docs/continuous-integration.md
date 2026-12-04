# Continuous Integration and Repository Quality Checks

The repository includes a GitHub Actions workflow at `.github/workflows/quality-checks.yml`.

## When it runs

The workflow runs on:
- Pushes to `main`.
- Pull requests targeting `main`.
- Manual dispatch from the GitHub Actions tab.

## Validation jobs

| Job | What it checks | What it does not prove |
|---|---|---|
| Repository structure | All 32 chapter folders, chapter READMEs, notebook source presence, exercise files, Mermaid diagrams and chapter mapping rows | It does not validate the correctness of chapter content |
| Python tests and syntax | Compiles the standalone generator, test and validation scripts; runs the Python unit-test suite | It does not compile Databricks notebook exports containing notebook magics, nor execute Spark code |
| Markdown links | Checks Markdown links using Lychee | External sites may rate-limit or temporarily block automated requests; investigate failures before merging |
| Mermaid diagrams | Renders every `.mmd` file using Mermaid CLI | A successful render does not guarantee that a diagram is semantically accurate or legible in print |

## Running checks locally

From the repository root:

```bash
python scripts/validate_repo_structure.py
python -m compileall -q datasets tests scripts
python -m unittest discover -s tests -v
```

To validate Mermaid diagrams locally, install Node.js 20 or later and run:

```bash
npx --yes @mermaid-js/mermaid-cli@11.4.2 \
  --input architecture/diagrams/chapter-01-workspace-to-delta.mmd \
  --output /tmp/chapter-01.svg
```

The workflow checks all diagram files. The local command above demonstrates the invocation for one diagram.

## Databricks notebook validation remains a separate release gate

Many chapter files use Databricks notebook source conventions, Spark APIs, workspace services, catalog permissions, cloud resources or account-specific configuration. They must be imported and tested in a compatible Databricks environment.

Before publication:
1. Record the Databricks Runtime and relevant library versions.
2. Configure a clean test catalog/schema and least-privilege identity.
3. Execute notebooks in chapter order and capture outputs.
4. Verify expected tables, files, model artifacts and workflow resources.
5. Test cleanup and ensure no cloud resources continue incurring cost.
6. Record environment-specific exclusions and known limitations.

A green GitHub Actions run is a repository quality signal, not a certification that all notebooks execute successfully in Databricks.
