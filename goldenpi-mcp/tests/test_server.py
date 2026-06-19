"""Tests for the MCP server CLI/env argument parsing."""

from __future__ import annotations

import pytest

from goldenpi_mcp.constants import config as CFG
from goldenpi_mcp.server import parse_server_args


def test_default_args(monkeypatch):
    monkeypatch.delenv("PORT", raising=False)
    monkeypatch.delenv(CFG.ENV_PORT, raising=False)
    monkeypatch.delenv(CFG.ENV_HOST, raising=False)
    monkeypatch.delenv(CFG.ENV_TRANSPORT, raising=False)

    args = parse_server_args([])

    assert args.transport == "sse"
    assert args.host == "0.0.0.0"
    assert args.port == 8080


def test_port_env_var(monkeypatch):
    monkeypatch.setenv("PORT", "1234")
    monkeypatch.delenv(CFG.ENV_PORT, raising=False)
    monkeypatch.delenv(CFG.ENV_HOST, raising=False)
    monkeypatch.delenv(CFG.ENV_TRANSPORT, raising=False)

    args = parse_server_args([])

    assert args.port == 1234
    assert args.host == "0.0.0.0"
    assert args.transport == "sse"


def test_goldenpi_mcp_port_env_var(monkeypatch):
    monkeypatch.delenv("PORT", raising=False)
    monkeypatch.setenv(CFG.ENV_PORT, "9000")
    monkeypatch.delenv(CFG.ENV_HOST, raising=False)
    monkeypatch.delenv(CFG.ENV_TRANSPORT, raising=False)

    args = parse_server_args([])

    assert args.port == 9000
    assert args.transport == "sse"


def test_port_env_takes_precedence_over_goldenpi_port(monkeypatch):
    monkeypatch.setenv("PORT", "1234")
    monkeypatch.setenv(CFG.ENV_PORT, "9000")

    args = parse_server_args([])

    assert args.port == 1234


def test_explicit_host_env_is_preserved_even_with_port(monkeypatch):
    monkeypatch.setenv("PORT", "1234")
    monkeypatch.setenv(CFG.ENV_HOST, "localhost")

    args = parse_server_args([])

    assert args.host == "localhost"


def test_transport_env_stdio(monkeypatch):
    monkeypatch.setenv(CFG.ENV_TRANSPORT, "stdio")
    monkeypatch.delenv("PORT", raising=False)

    args = parse_server_args([])

    assert args.transport == "stdio"


def test_cli_transport_stdio():
    args = parse_server_args(["--transport", "stdio"])

    assert args.transport == "stdio"


def test_cli_port_overrides_env(monkeypatch):
    monkeypatch.setenv("PORT", "1234")

    args = parse_server_args(["--port", "7777"])

    assert args.port == 7777


def test_cli_host_overrides_env(monkeypatch):
    monkeypatch.setenv(CFG.ENV_HOST, "localhost")

    args = parse_server_args(["--host", "127.0.0.1"])

    assert args.host == "127.0.0.1"
