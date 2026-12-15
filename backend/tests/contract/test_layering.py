"""The import-linter layering contract exists, is non-empty and is kept (Principle IV)."""

import configparser
from pathlib import Path

import pytest
from importlinter import configuration
from importlinter.application.use_cases import lint_imports

BACKEND_DIR = Path(__file__).resolve().parents[2]
CONFIG_PATH = BACKEND_DIR / ".importlinter"
CONTRACT_PREFIX = "importlinter:contract:"


def _read_config() -> configparser.ConfigParser:
    if not CONFIG_PATH.is_file():
        pytest.fail(f"missing import-linter config: {CONFIG_PATH.name}")
    parser = configparser.ConfigParser()
    parser.read(CONFIG_PATH, encoding="utf-8")
    return parser


def test_config_declares_root_package() -> None:
    parser = _read_config()
    assert parser.has_section("importlinter"), "no [importlinter] section"
    assert parser.get("importlinter", "root_package", fallback="").strip() == "rwb"


def test_config_has_layers_and_forbidden_contracts() -> None:
    parser = _read_config()
    contract_types = {
        parser.get(section, "type", fallback="")
        for section in parser.sections()
        if section.startswith(CONTRACT_PREFIX)
    }
    assert contract_types, "the import-linter config declares no contracts"
    assert {"layers", "forbidden"} <= contract_types


def test_contracts_are_kept() -> None:
    _read_config()
    configuration.configure()  # what the lint-imports CLI does before linting
    kept = lint_imports(
        config_filename=str(CONFIG_PATH), cache_dir=None, no_logo=True, is_debug_mode=True
    )
    assert kept, "import-linter reports a broken contract (see output above)"
