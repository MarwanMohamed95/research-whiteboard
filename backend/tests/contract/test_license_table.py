"""License table checks (constitution Principle II, FR-044).

Every declared dependency has a row in THIRD_PARTY_LICENSES.md, and so does every transitive
package (npm lockfile, installed Python environments) whose license is copyleft, weak copyleft,
attribution-requiring, missing or unknown.
"""

import importlib.util
import json
import shutil
from collections.abc import Mapping
from pathlib import Path
from types import ModuleType

import pytest

REPO_ROOT = Path(__file__).resolve().parents[3]
CHECKER_PATH = REPO_ROOT / "scripts" / "check_licenses.py"


def _load_checker() -> ModuleType:
    if not CHECKER_PATH.is_file():
        pytest.fail("missing scripts/check_licenses.py")
    spec = importlib.util.spec_from_file_location("check_licenses", CHECKER_PATH)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_every_declared_dependency_has_a_license_row() -> None:
    checker = _load_checker()
    missing = checker.find_missing(REPO_ROOT)
    assert missing == [], "dependencies without a row in THIRD_PARTY_LICENSES.md:\n" + "\n".join(
        missing
    )


def test_every_restricted_transitive_package_has_a_license_row() -> None:
    checker = _load_checker()
    missing = checker.find_restricted_transitive(REPO_ROOT)
    assert missing == [], "restricted packages without a row in THIRD_PARTY_LICENSES.md:\n" + (
        "\n".join(missing)
    )


SITE_PACKAGES = Path(".venv") / "lib" / "python3.12" / "site-packages"
PERMISSIVE_NPM = {
    "react": "MIT",
    "@testing-library/react": "MIT",
    "@testing-library/dom": "MIT",
}


def _write_dist(
    project_dir: Path,
    name: str,
    *,
    expression: str | None = None,
    license_field: str | None = None,
    classifiers: tuple[str, ...] = (),
) -> None:
    dist_info = project_dir / SITE_PACKAGES / f"{name.replace('-', '_')}-1.0.dist-info"
    dist_info.mkdir(parents=True)
    lines = ["Metadata-Version: 2.4", f"Name: {name}", "Version: 1.0"]
    if expression is not None:
        lines.append(f"License-Expression: {expression}")
    if license_field is not None:
        lines.append(f"License: {license_field}")
    lines += [f"Classifier: {classifier}" for classifier in classifiers]
    (dist_info / "METADATA").write_text("\n".join(lines) + "\n\n", encoding="utf-8")


def _write_uv_lock(project_dir: Path, project_name: str, packages: list[str]) -> None:
    entries = [f'[[package]]\nname = "{project_name}"\nsource = {{ editable = "." }}\n']
    entries += [
        f'[[package]]\nname = "{name}"\nversion = "1.0"\n'
        'source = { registry = "https://pypi.org/simple" }\n'
        for name in packages
    ]
    (project_dir / "uv.lock").write_text("version = 1\n\n" + "\n".join(entries), encoding="utf-8")


def _write_npm_lock(frontend_dir: Path, packages: Mapping[str, str | None]) -> None:
    entries: dict[str, dict[str, str]] = {"": {"name": "frontend"}}
    for name, license_id in packages.items():
        entry = {"version": "1.0.0"}
        if license_id is not None:
            entry["license"] = license_id
        entries[f"node_modules/{name}"] = entry
    (frontend_dir / "package-lock.json").write_text(
        json.dumps({"lockfileVersion": 3, "packages": entries}), encoding="utf-8"
    )


def _write_fake_repo(root: Path, table_rows: list[str]) -> None:
    (root / "backend").mkdir()
    (root / "backend" / "pyproject.toml").write_text(
        """
[project]
name = "rwb"
dependencies = ["FastAPI>=0.100", "pydantic[email]~=2.0"]

[dependency-groups]
dev = ["pytest>=8", "Import_Linter>=2", {include-group = "lint"}]
lint = ["ruff"]

[build-system]
requires = ["uv_build>=0.9"]
""",
        encoding="utf-8",
    )
    (root / "tts-sidecar").mkdir()
    (root / "tts-sidecar" / "pyproject.toml").write_text(
        '[project]\nname = "rwb-tts-sidecar"\ndependencies = []\n', encoding="utf-8"
    )
    (root / "frontend").mkdir()
    (root / "frontend" / "package.json").write_text(
        json.dumps(
            {
                "dependencies": {"react": "19.0.0"},
                "devDependencies": {"@testing-library/react": "16.0.0"},
            }
        ),
        encoding="utf-8",
    )
    _write_npm_lock(root / "frontend", PERMISSIVE_NPM)
    _write_uv_lock(root / "backend", "rwb", ["fastapi", "pydantic"])
    _write_dist(root / "backend", "rwb")
    _write_dist(root / "backend", "fastapi", expression="MIT")
    _write_dist(root / "backend", "pydantic", expression="MIT")
    _write_uv_lock(root / "tts-sidecar", "rwb-tts-sidecar", [])
    _write_dist(root / "tts-sidecar", "rwb-tts-sidecar", expression="GPL-3.0-or-later")
    table = "| Name | License | Status |\n|---|---|---|\n" + "\n".join(table_rows) + "\n"
    (root / "THIRD_PARTY_LICENSES.md").write_text(
        "# Third-Party Licenses\n\n## Libraries\n\n" + table, encoding="utf-8"
    )


def test_reports_each_dependency_without_a_row(tmp_path: Path) -> None:
    checker = _load_checker()
    _write_fake_repo(
        tmp_path,
        [
            "| FastAPI | MIT | verified |",
            "| Pydantic | MIT | verified |",
            "| pytest-httpserver | MIT | verified |",
            "| import-linter | BSD-2-Clause | verified |",
            "| ruff, uv (incl. `uv_build`) | MIT | verified |",
            "| Testing Library (`@testing-library/dom`) | MIT | verified |",
        ],
    )
    missing = checker.find_missing(tmp_path)
    # pytest only appears as part of "pytest-httpserver"; react only inside
    # "@testing-library/..."; neither counts as a row of its own.
    assert sorted(missing) == [
        "backend/pyproject.toml: pytest",
        "frontend/package.json: @testing-library/react",
        "frontend/package.json: react",
    ]


def test_no_missing_rows_when_every_dependency_is_listed(tmp_path: Path) -> None:
    checker = _load_checker()
    _write_fake_repo(
        tmp_path,
        [
            "| FastAPI, Pydantic | MIT | verified |",
            "| pytest | MIT | verified |",
            "| import-linter | BSD-2-Clause | verified |",
            "| ruff, uv (incl. `uv_build`) | MIT | verified |",
            "| React (`react`) | MIT | verified |",
            "| Testing Library (`@testing-library/react`) | MIT | verified |",
        ],
    )
    assert checker.find_missing(tmp_path) == []


def test_missing_manifest_is_reported(tmp_path: Path) -> None:
    checker = _load_checker()
    _write_fake_repo(tmp_path, ["| FastAPI | MIT | verified |"])
    (tmp_path / "tts-sidecar" / "pyproject.toml").unlink()
    missing = checker.find_missing(tmp_path)
    assert "tts-sidecar/pyproject.toml: manifest not found" in missing


@pytest.mark.parametrize(
    ("expression", "permissive"),
    [
        ("MIT", True),
        ("Apache-2.0 OR BSD-2-Clause", True),
        ("(MIT OR CC0-1.0)", True),
        ("BlueOak-1.0.0", True),
        ("Apache-2.0 WITH LLVM-exception", True),
        ("mit", True),
        ("MIT OR GPL-3.0-or-later", True),  # a permissive choice is available
        ("Apache-2.0 AND LGPL-3.0-or-later", False),
        ("Apache-2.0 AND LGPL-3.0-or-later AND MIT", False),
        ("LGPL-3.0-or-later", False),
        ("GPL-2.0-only", False),
        ("AGPL-3.0-or-later", False),
        ("MPL-2.0", False),
        ("EPL-2.0", False),
        ("CC-BY-4.0", False),
        ("CC-BY-SA-3.0", False),
        ("MIT AND CC-BY-4.0", False),
        ("SEE LICENSE IN LICENSE.md", False),
        ("UNLICENSED", False),
        ("", False),
        ("(MIT", False),
    ],
)
def test_license_expression_classification(expression: str, permissive: bool) -> None:
    checker = _load_checker()
    assert checker.is_permissive(expression) is permissive


ALL_DECLARED_ROWS = [
    "| FastAPI, Pydantic | MIT | verified |",
    "| pytest | MIT | verified |",
    "| import-linter | BSD-2-Clause | verified |",
    "| ruff, uv (incl. `uv_build`) | MIT | verified |",
    "| React (`react`) | MIT | verified |",
    "| Testing Library (`@testing-library/react`) | MIT | verified |",
]


def test_permissive_transitive_packages_need_no_row(tmp_path: Path) -> None:
    checker = _load_checker()
    _write_fake_repo(tmp_path, ALL_DECLARED_ROWS)
    # @testing-library/dom is locked but has no row: MIT needs none.
    assert checker.find_restricted_transitive(tmp_path) == []


def test_restricted_npm_packages_without_a_row_are_reported(tmp_path: Path) -> None:
    checker = _load_checker()
    _write_fake_repo(
        tmp_path, [*ALL_DECLARED_ROWS, "| Lightning CSS (`lightningcss-*`) | MPL-2.0 | verified |"]
    )
    _write_npm_lock(
        tmp_path / "frontend",
        {
            **PERMISSIVE_NPM,
            "packaging-like": "Apache-2.0 OR BSD-2-Clause",
            "caniuse-lite": "CC-BY-4.0",
            "lightningcss-linux-x64-gnu": "MPL-2.0",  # covered by the `lightningcss-*` row
            "@img/sharp-wasm32": "Apache-2.0 AND LGPL-3.0-or-later AND MIT",
            "next/node_modules/odd-license": "SEE LICENSE IN LICENSE.md",
            "no-license": None,
        },
    )
    assert sorted(checker.find_restricted_transitive(tmp_path)) == [
        "frontend/package-lock.json: @img/sharp-wasm32 (Apache-2.0 AND LGPL-3.0-or-later AND MIT)",
        "frontend/package-lock.json: caniuse-lite (CC-BY-4.0)",
        "frontend/package-lock.json: no-license (no license)",
        "frontend/package-lock.json: odd-license (SEE LICENSE IN LICENSE.md)",
    ]


def test_restricted_python_packages_without_a_row_are_reported(tmp_path: Path) -> None:
    checker = _load_checker()
    _write_fake_repo(tmp_path, ALL_DECLARED_ROWS)
    backend = tmp_path / "backend"
    _write_uv_lock(
        backend,
        "rwb",
        [
            "fastapi",
            "pydantic",
            "pathspec",
            "grimp",
            "sortedcontainers",
            "markdown-it-py",
            "mystery",
            "bare",
            "colorama",
            "hypothesis",
        ],
    )
    _write_dist(
        backend,
        "pathspec",
        classifiers=("License :: OSI Approved :: Mozilla Public License 2.0 (MPL 2.0)",),
    )
    _write_dist(
        backend,
        "grimp",
        license_field="BSD 2-Clause License",
        classifiers=("License :: OSI Approved :: BSD License",),
    )
    _write_dist(backend, "sortedcontainers", license_field="Apache 2.0")
    _write_dist(backend, "markdown-it-py", classifiers=("License :: OSI Approved :: MIT License",))
    _write_dist(backend, "mystery", license_field="All rights reserved")
    _write_dist(backend, "bare")
    _write_dist(backend, "hypothesis", expression="MPL-2.0")  # has a row below
    (tmp_path / "THIRD_PARTY_LICENSES.md").write_text(
        (tmp_path / "THIRD_PARTY_LICENSES.md").read_text(encoding="utf-8")
        + "| Hypothesis | MPL-2.0 | verified |\n",
        encoding="utf-8",
    )
    # colorama is locked (for another platform) but not installed: its license is unknown.
    # rwb-tts-sidecar is the project itself (GPL-3.0-or-later) and needs no row.
    assert sorted(checker.find_restricted_transitive(tmp_path)) == [
        "backend/.venv: bare (no license)",
        "backend/.venv: mystery (All rights reserved)",
        "backend/.venv: pathspec (MPL-2.0)",
        "backend/uv.lock: colorama (locked but not installed; license unknown)",
    ]


def test_missing_python_environment_is_reported(tmp_path: Path) -> None:
    checker = _load_checker()
    _write_fake_repo(tmp_path, ALL_DECLARED_ROWS)
    shutil.rmtree(tmp_path / "tts-sidecar" / ".venv")
    assert checker.find_restricted_transitive(tmp_path) == [
        "tts-sidecar/.venv: environment not found (run uv sync --project tts-sidecar)"
    ]


def test_missing_lockfile_is_reported(tmp_path: Path) -> None:
    checker = _load_checker()
    _write_fake_repo(tmp_path, ALL_DECLARED_ROWS)
    (tmp_path / "frontend" / "package-lock.json").unlink()
    assert checker.find_restricted_transitive(tmp_path) == [
        "frontend/package-lock.json: lockfile not found"
    ]
