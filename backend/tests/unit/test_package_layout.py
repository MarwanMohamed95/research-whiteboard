"""Smoke test: the `rwb` package and every layer subpackage import (Principle IV)."""

import importlib

import pytest

LAYER_PACKAGES = [
    "rwb",
    "rwb.domain",
    "rwb.application",
    "rwb.application.prompts",
    "rwb.ports",
    "rwb.worker",
    "rwb.api",
    "rwb.observability",
    "rwb.adapters",
    "rwb.adapters.storage_sqlite",
    "rwb.adapters.blobstore_fs",
    "rwb.adapters.fetch_http",
    "rwb.adapters.extract_pdf",
    "rwb.adapters.extract_html",
    "rwb.adapters.llm_ollama",
    "rwb.adapters.speech_piper",
    "rwb.adapters.render_skia",
    "rwb.adapters.encode_ffmpeg",
    "rwb.adapters.model_setup",
    "rwb.adapters.system_probe",
]


@pytest.mark.parametrize("module_name", LAYER_PACKAGES)
def test_layer_package_imports(module_name: str) -> None:
    module = importlib.import_module(module_name)
    assert module.__name__ == module_name


def test_launcher_entry_point_exists() -> None:
    main = importlib.import_module("rwb.main")
    assert callable(main.run)
