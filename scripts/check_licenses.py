#!/usr/bin/env python3
"""Check THIRD_PARTY_LICENSES.md against the project's dependencies.

Constitution Principle II and FR-044: every dependency is recorded in the license table before
it is adopted, and so is every package with a licensing restriction. Two checks run.

1. Declared dependencies. This script reads the three dependency manifests:

- backend/pyproject.toml and tts-sidecar/pyproject.toml: [project] dependencies, optional
  dependencies, every [dependency-groups] group and [build-system] requires;
- frontend/package.json: dependencies, devDependencies, optionalDependencies and
  peerDependencies;

and checks that each package name appears in the first column of a table row in
THIRD_PARTY_LICENSES.md. Names are compared case-insensitively, with `-`, `_` and `.` treated
alike (PEP 503), and must stand alone: `pytest` is not matched by a `pytest-httpserver` row, nor
`react` by `@testing-library/react`. A row may name its packages in backticks, for example
"Testing Library (`@testing-library/react`, `@testing-library/dom`)". A backticked name may end
in `*` to cover a family of packages, for example `@img/sharp-libvips-*`.

2. Transitive packages. Every package in frontend/package-lock.json (all platforms; the license
is recorded in the lockfile), every distribution installed in backend/.venv and
tts-sidecar/.venv (license from its metadata: License-Expression, then License, then the
license classifiers), and every package in their uv.lock files must either have a permissive
license or have a row. Not permissive means copyleft, weak copyleft or attribution-requiring
(GPL, LGPL, AGPL, MPL, EPL, CC-BY and so on), or a license that is missing or not recognized.
A package that is locked but not installed on this machine (for example a Windows-only one)
has an unknown license here and needs a row. The projects themselves are not checked.

Limits: packages vendored inside another package (such as Next.js's `next/dist/compiled/`) are
not in the lockfile and are not seen; record them by hand. The Python environments must exist
(`uv sync --project backend`, `uv sync --project tts-sidecar`).

Usage: check_licenses.py [REPO_ROOT]. Exits 1 and lists the problems when any are found.
"""

from __future__ import annotations

import email
import fnmatch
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

NPM_LOCKFILE = "frontend/package-lock.json"

# SPDX identifiers treated as permissive: no copyleft and no attribution duty beyond keeping the
# license notice. Anything else, including an unrecognized license, needs a row.
PERMISSIVE_LICENSES = frozenset(
    license_id.lower()
    for license_id in (
        "0BSD",
        "Apache-2.0",
        "BlueOak-1.0.0",
        "BSD-2-Clause",
        "BSD-3-Clause",
        "BSL-1.0",
        "CC0-1.0",
        "HPND",
        "ISC",
        "MIT",
        "MIT-0",
        "MIT-CMU",
        "PSF-2.0",
        "Python-2.0",
        "Unlicense",
        "Zlib",
    )
)

# Free-text License fields and license classifiers found in Python metadata, mapped to SPDX.
# The generic "BSD License" classifier is deliberately absent: it does not say which BSD.
PYTHON_LICENSE_ALIASES = {
    "mit": "MIT",
    "mit license": "MIT",
    "bsd 2-clause license": "BSD-2-Clause",
    "bsd 2-clause": "BSD-2-Clause",
    "simplified bsd": "BSD-2-Clause",
    "bsd 3-clause license": "BSD-3-Clause",
    "bsd 3-clause": "BSD-3-Clause",
    "new bsd license": "BSD-3-Clause",
    "apache 2.0": "Apache-2.0",
    "apache license 2.0": "Apache-2.0",
    "apache license, version 2.0": "Apache-2.0",
    "apache software license": "Apache-2.0",
    "isc license": "ISC",
    "isc license (iscl)": "ISC",
    "python software foundation license": "PSF-2.0",
    "mozilla public license 2.0 (mpl 2.0)": "MPL-2.0",
    "the unlicense (unlicense)": "Unlicense",
    "mit no attribution license (mit-0)": "MIT-0",
    "zero-clause bsd (0bsd)": "0BSD",
}

_REQUIREMENT_NAME = re.compile(r"^\s*([A-Za-z0-9][A-Za-z0-9._-]*)")
_SEPARATOR_CELL = re.compile(r"^:?-+:?$")
_BACKTICKED = re.compile(r"`([^`]+)`")
_LICENSE_TOKEN = re.compile(r"\(|\)|[^\s()]+")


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
    """True when the package name stands alone in some row's first cell, or matches a
    backticked pattern ending in `*` there."""
    key = normalize(name)
    pattern = re.compile(r"(?<![a-z0-9@/_.-])" + re.escape(key) + r"(?![a-z0-9@/_.-])")
    for cell in cells:
        if pattern.search(cell):
            return True
        for token in _BACKTICKED.findall(cell):
            if "*" in token and fnmatch.fnmatchcase(key, token):
                return True
    return False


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


class _ExpressionError(ValueError):
    pass


def is_permissive(expression: str) -> bool:
    """True when an SPDX license expression allows use without copyleft or attribution duties.

    `A OR B` is permissive when either choice is; `A AND B` only when both are. `X WITH
    exception` is judged by X. A malformed or unrecognized expression is not permissive.
    """
    tokens = _LICENSE_TOKEN.findall(expression)
    position = 0

    def peek() -> str | None:
        return tokens[position] if position < len(tokens) else None

    def take() -> str:
        nonlocal position
        token = peek()
        if token is None:
            raise _ExpressionError("unexpected end")
        position += 1
        return token

    def is_operator(token: str | None) -> bool:
        return token is not None and token.upper() in {"AND", "OR", "WITH"}

    def parse_or() -> bool:
        result = parse_and()
        while (token := peek()) is not None and token.upper() == "OR":
            take()
            result = parse_and() or result
        return result

    def parse_and() -> bool:
        result = parse_atom()
        while (token := peek()) is not None and token.upper() == "AND":
            take()
            result = parse_atom() and result
        return result

    def parse_atom() -> bool:
        item = take()
        if item == "(":
            result = parse_or()
            if take() != ")":
                raise _ExpressionError("missing )")
            return result
        if item == ")" or is_operator(item):
            raise _ExpressionError(f"unexpected {item}")
        if (following := peek()) is not None and following.upper() == "WITH":
            take()
            exception = take()
            if exception in {"(", ")"} or is_operator(exception):
                raise _ExpressionError("bad exception")
        return item.lower() in PERMISSIVE_LICENSES

    try:
        result = parse_or()
    except _ExpressionError:
        return False
    return result if position == len(tokens) else False


def _python_license(metadata: email.message.Message) -> str | None:
    """The license of an installed distribution, as SPDX where it can be recognized."""
    expression = (metadata.get("License-Expression") or "").strip()
    if expression:
        return PYTHON_LICENSE_ALIASES.get(expression.lower(), expression)

    license_text = next(
        (line.strip() for line in (metadata.get("License") or "").splitlines() if line.strip()),
        "",
    )
    recognized = PYTHON_LICENSE_ALIASES.get(license_text.lower())
    if recognized:
        return recognized
    if license_text and is_permissive(license_text):
        return license_text

    from_classifiers = []
    for classifier in metadata.get_all("Classifier") or []:
        if classifier.startswith("License ::"):
            label = classifier.split("::")[-1].strip()
            from_classifiers.append(PYTHON_LICENSE_ALIASES.get(label.lower(), label))
    if from_classifiers:
        return " OR ".join(from_classifiers)
    return license_text or None


def _installed_distributions(project_dir: Path) -> dict[str, tuple[str, str | None]] | None:
    """Installed distributions of a uv project: normalized name -> (name, license)."""
    venv = project_dir / ".venv"
    if not venv.is_dir():
        return None
    installed: dict[str, tuple[str, str | None]] = {}
    for metadata_file in sorted(venv.glob("lib/python*/site-packages/*.dist-info/METADATA")):
        metadata = email.message_from_bytes(metadata_file.read_bytes())
        name = metadata.get("Name")
        if name:
            installed[normalize(name)] = (name, _python_license(metadata))
    return installed


def _locked_python_packages(lockfile: Path) -> list[str]:
    data: dict[str, Any] = tomllib.loads(lockfile.read_text(encoding="utf-8"))
    return [package["name"] for package in data.get("package", [])]


def _project_name(pyproject: Path) -> str | None:
    if not pyproject.is_file():
        return None
    data: dict[str, Any] = tomllib.loads(pyproject.read_text(encoding="utf-8"))
    name = data.get("project", {}).get("name")
    return name if isinstance(name, str) else None


def _python_problems(repo_root: Path, project: str, cells: list[str]) -> list[str]:
    project_dir = repo_root / project
    own_name = _project_name(project_dir / "pyproject.toml")
    own_key = normalize(own_name) if own_name else None
    problems: list[str] = []

    lockfile = project_dir / "uv.lock"
    if not lockfile.is_file():
        return [f"{project}/uv.lock: lockfile not found"]
    installed = _installed_distributions(project_dir)
    if installed is None:
        return [f"{project}/.venv: environment not found (run uv sync --project {project})"]

    for key, (name, license_id) in sorted(installed.items()):
        if key == own_key:
            continue
        if license_id is not None and is_permissive(license_id):
            continue
        if not has_row(name, cells):
            problems.append(f"{project}/.venv: {name} ({license_id or 'no license'})")

    for name in sorted(_locked_python_packages(lockfile)):
        key = normalize(name)
        if key == own_key or key in installed:
            continue
        if not has_row(name, cells):
            problems.append(
                f"{project}/uv.lock: {name} (locked but not installed; license unknown)"
            )
    return problems


def _npm_problems(repo_root: Path, cells: list[str]) -> list[str]:
    lockfile = repo_root / NPM_LOCKFILE
    if not lockfile.is_file():
        return [f"{NPM_LOCKFILE}: lockfile not found"]
    data: dict[str, Any] = json.loads(lockfile.read_text(encoding="utf-8"))
    packages: set[tuple[str, str | None]] = set()
    for path, entry in data.get("packages", {}).items():
        if not path or entry.get("link"):
            continue  # the project itself, or a workspace link
        name = entry.get("name") or path.rsplit("node_modules/", 1)[-1]
        license_id = entry.get("license")
        packages.add((name, license_id if isinstance(license_id, str) else None))

    problems: list[str] = []
    for name, license_id in sorted(packages, key=lambda item: (item[0], item[1] or "")):
        if license_id is not None and is_permissive(license_id):
            continue
        if not has_row(name, cells):
            problems.append(f"{NPM_LOCKFILE}: {name} ({license_id or 'no license'})")
    return problems


def find_restricted_transitive(repo_root: Path) -> list[str]:
    """Return "<source>: <package> (<license>)" for every package, declared or transitive,
    whose license is not permissive (or is missing or unknown) and that has no row."""
    cells = table_names(repo_root / LICENSE_TABLE)
    problems = _npm_problems(repo_root, cells)
    for manifest in PYTHON_MANIFESTS:
        problems += _python_problems(repo_root, manifest.split("/", 1)[0], cells)
    return problems


def main(argv: list[str]) -> int:
    repo_root = Path(argv[1]) if len(argv) > 1 else Path(__file__).resolve().parents[1]
    missing = find_missing(repo_root)
    restricted = find_restricted_transitive(repo_root)
    if missing:
        print(f"Declared dependencies without a row in {LICENSE_TABLE}:")
        for entry in missing:
            print(f"  {entry}")
    if restricted:
        print(
            "Packages with a copyleft, weak-copyleft, attribution, missing or unknown license"
            f" and no row in {LICENSE_TABLE}:"
        )
        for entry in restricted:
            print(f"  {entry}")
    if missing or restricted:
        return 1
    print(
        f"Every declared dependency has a row in {LICENSE_TABLE}, and so does every"
        " transitive package whose license is not permissive."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
