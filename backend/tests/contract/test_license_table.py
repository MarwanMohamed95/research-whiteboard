"""Every declared dependency has a row in THIRD_PARTY_LICENSES.md (Principle II, FR-044)."""

import importlib.util
import json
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
