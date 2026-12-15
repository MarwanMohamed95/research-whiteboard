"""Shared test configuration.

Test groups (markers are registered in pyproject.toml and enforced with --strict-markers):

- default (no marker): fast tests, run after every change. Plain `pytest` runs only these,
  because `addopts` adds `-m "not eval and not gpu"`.
- `@pytest.mark.eval`: slow evaluations that need no GPU. Excluded by default; run at every
  phase checkpoint, on any machine, by `scripts/check.sh --eval` (`pytest -m eval`).
- `@pytest.mark.gpu`: evaluations and benchmarks that need the benchmark machine: its GPU,
  Ollama or an installed model (the language model or the voice). Excluded by default; run
  with `pytest -m gpu` at the checkpoints the plan assigns them to.

Evaluation tests live in `tests/eval/`.

Network guard (NFR-001): tests run offline. Any socket connection to a non-loopback address,
and any name lookup for a host other than `localhost`, raises `NetworkBlockedError`. Tests
that need a server start one on 127.0.0.1 or ::1.
"""

from __future__ import annotations

import ipaddress
import socket
from collections.abc import Iterator
from typing import Any

import pytest

pytest_plugins = ["pytester"]

_LOCAL_HOST_NAMES = {"localhost", "localhost.localdomain", "ip6-localhost", "ip6-loopback"}


class NetworkBlockedError(RuntimeError):
    """Raised when a test tries to reach the network beyond the loopback interface."""


def _is_ip_literal(host: str) -> bool:
    try:
        ipaddress.ip_address(host.split("%", 1)[0])
    except ValueError:
        return False
    return True


def _is_loopback_host(host: object) -> bool:
    if not isinstance(host, str):
        return False
    if host.lower() in _LOCAL_HOST_NAMES:
        return True
    try:
        return ipaddress.ip_address(host.split("%", 1)[0]).is_loopback
    except ValueError:
        return False


def _check_address(sock: socket.socket, address: Any) -> None:
    if sock.family not in (socket.AF_INET, socket.AF_INET6):
        return  # Unix domain sockets and socket pairs stay on this machine.
    host = address[0] if isinstance(address, tuple) and address else address
    if not _is_loopback_host(host):
        raise NetworkBlockedError(
            f"network access blocked in tests: connection to {host!r} is not loopback"
        )


@pytest.fixture(autouse=True, scope="session")
def _block_non_loopback_network() -> Iterator[None]:
    original_connect = socket.socket.connect
    original_connect_ex = socket.socket.connect_ex
    original_getaddrinfo = socket.getaddrinfo

    def guarded_connect(self: socket.socket, address: Any) -> None:
        _check_address(self, address)
        original_connect(self, address)

    def guarded_connect_ex(self: socket.socket, address: Any) -> int:
        _check_address(self, address)
        return original_connect_ex(self, address)

    def guarded_getaddrinfo(host: Any, *args: Any, **kwargs: Any) -> Any:
        if host is not None:
            name = host.decode() if isinstance(host, bytes) else str(host)
            if not (_is_loopback_host(name) or _is_ip_literal(name)):
                raise NetworkBlockedError(
                    f"network access blocked in tests: name lookup for {name!r}"
                )
        return original_getaddrinfo(host, *args, **kwargs)

    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(socket.socket, "connect", guarded_connect)
        patch.setattr(socket.socket, "connect_ex", guarded_connect_ex)
        patch.setattr(socket, "getaddrinfo", guarded_getaddrinfo)
        yield
