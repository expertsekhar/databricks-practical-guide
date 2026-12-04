#!/usr/bin/env python3
"""Validate the companion repository's chapter and learning-asset structure.

This check is intentionally independent of Databricks workspace services.
It validates file presence and chapter mapping, not notebook execution.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CHAPTER_COUNT = 32


def fail(message: str) -> None:
    print(f"ERROR: {message}", file=sys.stderr)
    raise SystemExit(1)


def main() -> None:
    notebooks_root = ROOT / "notebooks"
    exercises_root = ROOT / "exercises"
    diagrams_root = ROOT / "architecture" / "diagrams"
    mapping_path = ROOT / "docs" / "chapter-mapping.md"

    if not notebooks_root.is_dir():
        fail("notebooks/ directory is missing")
    if not exercises_root.is_dir():
        fail("exercises/ directory is missing")
    if not diagrams_root.is_dir():
        fail("architecture/diagrams/ directory is missing")
    if not mapping_path.is_file():
        fail("docs/chapter-mapping.md is missing")

    errors: list[str] = []
    for number in range(1, CHAPTER_COUNT + 1):
        chapter = f"{number:02d}"
        folder = notebooks_root / f"chapter-{chapter}"
        if not folder.is_dir():
            errors.append(f"Missing {folder.relative_to(ROOT)}")
            continue

        if not (folder / "README.md").is_file():
            errors.append(f"Missing README in chapter {chapter}")

        notebook_files = list(folder.glob("*.py")) + list(folder.glob("*.sql"))
        if not notebook_files:
            errors.append(f"No Python or SQL notebook source in chapter {chapter}")

        exercise_files = list(exercises_root.glob(f"chapter-{chapter}-*"))
        if not exercise_files:
            errors.append(f"No exercise file for chapter {chapter}")

        diagram_files = list(diagrams_root.glob(f"chapter-{chapter}-*.mmd"))
        if not diagram_files:
            errors.append(f"No Mermaid diagram for chapter {chapter}")

    mapping = mapping_path.read_text(encoding="utf-8")
    chapter_rows = [int(value) for value in re.findall(r"^\| Chapter (\d+)\s+—", mapping, flags=re.MULTILINE)]
    expected = list(range(1, CHAPTER_COUNT + 1))
    if sorted(chapter_rows) != expected:
        errors.append(
            "Chapter mapping must contain exactly one row for each chapter 1–32; "
            f"found {len(chapter_rows)} chapter rows"
        )
    if "\\n" in mapping:
        errors.append("Chapter mapping contains literal escaped newline sequences")

    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        raise SystemExit(1)

    print(
        f"Repository structure OK: {CHAPTER_COUNT} chapter folders, "
        f"{len(chapter_rows)} mapping rows, exercise and diagram assets present."
    )


if __name__ == "__main__":
    main()
