"""FastMCP server entrypoint for GoldenPi bond discovery tools."""

from __future__ import annotations

import argparse
import os
from typing import Sequence

# Import tool modules so they register themselves with the shared mcp instance.
from .tools import mcp
from .tools import bond_details  # noqa: F401
from .tools import list_bonds  # noqa: F401
from .tools import search_bonds  # noqa: F401

from .constants import config as CFG


def _transport_default() -> str:
    return os.getenv(CFG.ENV_TRANSPORT, CFG.DEFAULT_TRANSPORT)


def _host_default() -> str:
    # Render and similar platforms expose a dynamic PORT. Bind to all interfaces
    # unless the host was explicitly configured via GOLDENPI_MCP_HOST.
    if os.getenv("PORT") and os.getenv(CFG.ENV_HOST) is None:
        return "0.0.0.0"
    return os.getenv(CFG.ENV_HOST, CFG.DEFAULT_HOST)


def _port_default() -> int:
    # Render sets PORT dynamically; prefer it over our own env var.
    return int(os.getenv("PORT", os.getenv(CFG.ENV_PORT, str(CFG.DEFAULT_PORT))))


def parse_server_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    """Parse CLI/env args for the MCP server."""
    parser = argparse.ArgumentParser(description="GoldenPi Bonds MCP Server")
    parser.add_argument(
        "--transport",
        choices=["stdio", "sse"],
        default=_transport_default(),
        help="MCP transport protocol",
    )
    parser.add_argument(
        "--host",
        default=_host_default(),
        help="SSE server host",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=_port_default(),
        help="SSE server port",
    )
    return parser.parse_args(list(argv) if argv is not None else None)


def main(argv: Sequence[str] | None = None) -> None:
    """CLI entrypoint."""
    args = parse_server_args(argv)

    if args.transport == "sse":
        mcp.run(transport="sse", host=args.host, port=args.port)
    else:
        mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
