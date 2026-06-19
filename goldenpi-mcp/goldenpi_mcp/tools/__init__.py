"""GoldenPi MCP tools package.

Import the individual tool modules so they register themselves with the
shared ``mcp`` instance, then run the server via ``goldenpi_mcp.server``.
"""

from __future__ import annotations

from fastmcp import FastMCP

mcp = FastMCP("goldenpi-bonds")

__all__ = ["mcp"]
