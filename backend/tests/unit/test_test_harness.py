"""The test harness itself: marker selection, strict markers and the offline guard.

Refs: NFR-001 (no network during tests), Principle V.
"""

import socket
import tomllib
from pathlib import Path

import pytest

PYPROJECT = Path(__file__).resolve().parents[2] / "pyproject.toml"


def _real_pytest_ini() -> str:
    """Render the project's real [tool.pytest.ini_options] as a pytest.ini."""
    options = tomllib.loads(PYPROJECT.read_text(encoding="utf-8"))["tool"]["pytest"]["ini_options"]
    markers = "\n    ".join(options["markers"])
    addopts = options["addopts"]
    if isinstance(addopts, list):
        addopts = " ".join(addopts)
    return f"[pytest]\naddopts = {addopts}\nmarkers =\n    {markers}\n"


@pytest.fixture
def project_pytester(pytester: pytest.Pytester) -> pytest.Pytester:
    pytester.makefile(".ini", pytest=_real_pytest_ini())
    return pytester


def test_default_run_deselects_eval_and_gpu(project_pytester: pytest.Pytester) -> None:
    project_pytester.makepyfile(
        """
        import pytest

        def test_fast():
            pass

        @pytest.mark.eval
        def test_slow_cpu():
            pass

        @pytest.mark.gpu
        def test_needs_gpu():
            pass
        """
    )
    result = project_pytester.runpytest()
    result.assert_outcomes(passed=1, deselected=2)


@pytest.mark.parametrize("marker", ["eval", "gpu"])
def test_marker_group_can_be_selected(project_pytester: pytest.Pytester, marker: str) -> None:
    project_pytester.makepyfile(
        f"""
        import pytest

        def test_fast():
            pass

        @pytest.mark.{marker}
        def test_marked():
            pass
        """
    )
    result = project_pytester.runpytest("-m", marker)
    result.assert_outcomes(passed=1, deselected=1)


def test_unregistered_marker_fails_the_run(project_pytester: pytest.Pytester) -> None:
    project_pytester.makepyfile(
        """
        import pytest

        @pytest.mark.not_a_registered_marker
        def test_anything():
            pass
        """
    )
    result = project_pytester.runpytest()
    assert result.ret != 0
    result.stdout.fnmatch_lines(["*not_a_registered_marker*not found in*markers*"])


def test_connection_to_non_loopback_address_is_blocked() -> None:
    # 192.0.2.1 is TEST-NET-1 (RFC 5737); without the guard this would time out instead.
    with pytest.raises(RuntimeError, match="blocked"):
        socket.create_connection(("192.0.2.1", 80), timeout=0.5)


def test_name_resolution_of_remote_hosts_is_blocked() -> None:
    with pytest.raises(RuntimeError, match="blocked"):
        socket.getaddrinfo("example.com", 443)


def test_loopback_connections_are_allowed() -> None:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
        server.bind(("127.0.0.1", 0))
        server.listen(1)
        port = server.getsockname()[1]
        with socket.create_connection(("127.0.0.1", port), timeout=1):
            pass
        with socket.create_connection(("localhost", port), timeout=1):
            pass
