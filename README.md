# Databricks: A Practical Guide by Example

**Companion repository** for the book by **Satya Sekhar Das Mandal**.

This repository turns the book's concepts into a progressive, hands-on implementation. It is designed for readers who want to understand Databricks and build production-minded lakehouse solutions through Python, PySpark, and SQL.

> The examples use a fictional retail enterprise, **GlobalMart**, so that concepts introduced in one chapter can be reused and extended throughout the book.

## What you will build

- A Databricks Lakehouse foundation and workspace-ready project structure.
- A medallion data platform with Bronze, Silver, and Gold layers.
- Batch and incremental ingestion, transformations, data quality, and orchestration.
- Streaming and change data capture patterns.
- Governed data assets, analytics, machine learning, and generative AI examples.
- A capstone solution that brings the components together.

## Technology direction

| Area | Primary choice |
|---|---|
| Platform | Databricks |
| Languages | Python, PySpark, SQL |
| Data format | Delta Lake |
| Architecture | Medallion / Lakehouse |
| Cloud examples | AWS-oriented, with portability notes where practical |
| Business scenario | GlobalMart retail enterprise |

Databricks and cloud service capabilities evolve. Each implementation chapter should state the assumptions, runtime or API requirements, and any version-sensitive configuration it uses. Prefer supported current APIs and avoid embedding credentials or environment-specific identifiers.

## Repository map

| Path | Purpose |
|---|---|
| `docs/` | Book mapping, learning path, setup, and glossary |
| `architecture/` | System diagrams and architecture notes |
| `datasets/` | Synthetic data and reproducible data generators |
| `notebooks/` | Chapter-aligned notebooks |
| `sql/` | Reusable SQL scripts |
| `src/` | Reusable Python implementation modules |
| `labs/` | Guided practical labs |
| `exercises/` | Reader exercises and worked solutions |
| `capstone/` | End-to-end GlobalMart implementation |
| `tests/` | Automated tests and validation |
| `deployment/` | Environment and deployment examples |
| `resources/` | Supporting references and learning aids |

## Learning sequence

1. Read the chapter and review its architecture.
2. Check the chapter folder's README for prerequisites and expected outcomes.
3. Run the notebook or SQL scripts in order.
4. Complete the exercises before opening the solutions.
5. Validate the result using the provided checks.

Start with [the learning path](docs/learning-path.md), then follow the [setup guide](docs/setup-guide.md).

## Safety and cost

Databricks workspaces and cloud resources can incur charges. Use a development workspace, small datasets, and appropriately sized compute. Stop or terminate compute when finished. Never commit access tokens, passwords, secret scopes, private customer data, or cloud credentials. Use the supplied synthetic data.

## Book alignment

The chapter-to-repository mapping is maintained in [docs/chapter-mapping.md](docs/chapter-mapping.md). Notebook and lab names will follow the final book table of contents; this mapping is intended to keep code and manuscript versions aligned.

## Automated quality checks

The repository runs GitHub Actions checks for chapter structure, Python tests, Markdown links and Mermaid diagram rendering. See the [continuous integration guide](docs/continuous-integration.md). A passing CI run does not replace execution in a Databricks workspace.

## Repository quality and publication readiness

See the [repository quality review](docs/repository-quality-review.md) for the verified chapter inventory, documentation correction and remaining release-readiness gates. Notebook source files are committed learning assets; live Databricks execution and environment-specific validation remain required before publication.

## License

The repository license will be specified in [LICENSE](LICENSE). Unless and until a license is added, all rights are reserved by the copyright holder. See [CONTRIBUTING.md](CONTRIBUTING.md) for contribution guidance.
