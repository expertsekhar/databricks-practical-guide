# Setup Guide

## 1. Get the code

Clone the repository or download a ZIP from GitHub:

```bash
git clone https://github.com/expertsekhar/databricks-practical-guide.git
cd databricks-practical-guide
```

## 2. Review the chapter requirements

Before running a notebook, read its chapter README. Confirm the required Databricks runtime, compute type, permissions, catalog/schema prerequisites, and any cloud-specific services.

## 3. Configure your workspace

Use your organisation's approved authentication and workspace connectivity approach. Do not place personal access tokens or cloud credentials in the repository. Keep workspace-specific values in secure configuration.

## 4. Start with synthetic data

The GlobalMart data generators will provide reproducible sample data. Prefer generated datasets over importing real customer or business records.

## 5. Import and run notebooks

Import the relevant notebook into your workspace using the supported Databricks Git or workspace import workflow. Run setup cells first, then execute the notebook in order.

## 6. Clean up

Remove temporary tables and files when the lab instructs you to do so. Stop or terminate compute after use. Review cloud resources created by a lab to avoid ongoing charges.

## Troubleshooting

- **Permission errors:** verify workspace, catalog, schema, volume, and compute permissions.
- **Missing table or path:** confirm the setup cells completed and the configured catalog/schema.
- **Runtime mismatch:** compare the chapter's tested runtime with the runtime selected for your cluster.
- **Unexpected output:** regenerate the synthetic input data and rerun from a clean state where appropriate.
