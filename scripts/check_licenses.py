#!/usr/bin/env python3
"""List declared dependencies that have no row in THIRD_PARTY_LICENSES.md.

Constitution Principle II and FR-044: every dependency is recorded in the license table before
it is adopted. This script reads the three dependency manifests:

- backend/pyproject.toml and tts-sidecar/pyproject.toml: [project] dependencies, optional
  dependencies, every [dependency-groups] group and [build-system] requires;
- frontend/package.json: dependencies, devDependencies, optionalDependencies and
  peerDependencies;

and checks that each package name appears in the first column of a table row in
THIRD_PARTY_LICENSES.md. Names are compared case-insensitively, with `-`, `_` and `.` treated
alike (PEP 503), and must stand alone: `pytest` is not matched by a `pytest-httpserver` row, nor
`react` by `@testing-library/react`. A row may name its packages in backticks, for example
"Testing Library (`@testing-library/react`, `@testing-library/dom`)".

Usage: check_licenses.py [REPO_ROOT]. Exits 1 and lists the missing rows when any are missing.
"""

from __future__ import annotations

import json
import re
import sys
import tomllib
from pathlib import Path
from typing import Any

PYTHON_MANIFESTS = ("backend/pyproject.toml", "tts-sidecar/pyproject.toml")
NPM_MANIFESTS = ("frontend/package.json",)
LICENSE_TABLE = "THIRD_PARTY_LICENSES.md"
NPM_DEPENDENCY_FIELDS = (
    "dependencies",
    "devDependencies",
    "optionalDependencies",
    "peerDependencies",
)

_REQUIREMENT_NAME = re.compile(r"^\s*([A-Za-z0-9][A-Za-z0-9._-]*)")
_SEPARATOR_CELL = re.compile(r"^:?-+:?$")


def normalize(name: str) -> str:
    """Lower-case a package name and treat runs of `-`, `_` and `.` as one `-`."""
    return re.sub(r"[-_.]+", "-", name).lower()


def python_dependencies(pyproject: Path) -> list[str]:
    """Package names declared in a pyproject.toml, in declaration order."""
    data: dict[str, Any] = tomllib.loads(pyproject.read_text(encoding="utf-8"))
    requirements: list[Any] = []
    project = data.get("project", {})
    requirements += project.get("dependencies", [])
    for group in project.get("optional-dependencies", {}).values():
        requirements += group
    for group in data.get("dependency-groups", {}).values():
        requirements += group  # {include-group = ...} entries are skipped below
    requirements += data.get("build-system", {}).get("requires", [])

    names: list[str] = []
    for requirement in requirements:
        if not isinstance(requirement, str):
            continue
        match = _REQUIREMENT_NAME.match(requirement)
        if match:
            names.append(match.group(1))
    return names


def npm_dependencies(package_json: Path) -> list[str]:
    """Package names declared in a package.json, in declaration order."""
    data: dict[str, Any] = json.loads(package_json.read_text(encoding="utf-8"))
    names: list[str] = []
    for field in NPM_DEPENDENCY_FIELDS:
        names += list(data.get(field, {}))
    return names


def table_names(license_table: Path) -> list[str]:
    """The normalized first-column cell of every table row in the license document."""
    cells: list[str] = []
    for line in license_table.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if not stripped.startswith("|"):
            continue
        parts = stripped.split("|")
        if len(parts) < 3:
            continue
        cell = parts[1].strip()
        if not cell or _SEPARATOR_CELL.match(cell):
            continue
        cells.append(normalize(cell))
    return cells


def has_row(name: str, cells: list[str]) -> bool:
    """True when the package name stands alone in some row's first cell."""
    pattern = re.compile(r"(?<![a-z0-9@/_.-])" + re.escape(normalize(name)) + r"(?![a-z0-9@/_.-])")
    return any(pattern.search(cell) for cell in cells)


def find_missing(repo_root: Path) -> list[str]:
    """Return "<manifest>: <package>" for every declared dependency without a row.

    A manifest that does not exist is reported as "<manifest>: manifest not found".
    """
    cells = table_names(repo_root / LICENSE_TABLE)
    missing: list[str] = []
    manifests = [(path, python_dependencies) for path in PYTHON_MANIFESTS] + [
        (path, npm_dependencies) for path in NPM_MANIFESTS
    ]
    for relative_path, read_names in manifests:
        manifest = repo_root / relative_path
        if not manifest.is_file():
            missing.append(f"{relative_path}: manifest not found")
            continue
        seen: set[str] = set()
        for name in read_names(manifest):
            key = normalize(name)
            if key in seen:
                continue
            seen.add(key)
            if not has_row(name, cells):
                missing.append(f"{relative_path}: {name}")
    return missing


def main(argv: list[str]) -> int:
    repo_root = Path(argv[1]) if len(argv) > 1 else Path(__file__).resolve().parents[1]
    missing = find_missing(repo_root)
    if missing:
        print(f"Dependencies without a row in {LICENSE_TABLE}:")
        for entry in missing:
            print(f"  {entry}")
        return 1
    print(f"Every declared dependency has a row in {LICENSE_TABLE}.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
