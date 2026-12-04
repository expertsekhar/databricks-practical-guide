# Contributing

Thank you for helping improve the Databricks: A Practical Guide by Example companion.

## Contribution principles

- Keep examples practical, reproducible, and aligned with the relevant book chapter.
- Prefer clear, idiomatic Python, PySpark, and SQL.
- Include assumptions, prerequisites, expected outputs, and validation steps.
- Use synthetic or appropriately anonymised data only.
- Do not commit secrets, credentials, private keys, tokens, or production data.
- Explain version-sensitive Databricks, Spark, Delta Lake, and cloud behaviour.

## Suggested workflow

1. Open an issue describing the proposed correction or enhancement.
2. Keep changes focused and chapter-scoped.
3. Add or update tests where applicable.
4. Update the relevant README and chapter mapping.
5. Submit a pull request with a concise description and validation evidence.

## Notebook standards

- Explain the purpose and expected result at the beginning.
- Keep setup separate from the core lesson.
- Use deterministic synthetic inputs where possible.
- Add comments for non-obvious transformations.
- Avoid hard-coded workspace paths, catalog names, credentials, and cloud account identifiers.
- Include cleanup instructions for resources that can incur cost.
