"""Singleton MCP client manager that loads tools once at application startup."""

from __future__ import annotations

import asyncio
import os
from contextlib import AbstractAsyncContextManager
from typing import Any

from langchain_core.tools import StructuredTool
from mcp import ClientSession
from mcp.client.sse import sse_client
from mcp.client.stdio import StdioServerParameters, stdio_client

from ..config import settings
from ..logging_config import get_logger
from .tools import load_mcp_tools


logger = get_logger("mcp.manager")


def _wrap_with_timeout(method, timeout: float):
    """Wrap an async session method with asyncio.wait_for."""

    async def wrapper(*args: Any, **kwargs: Any):
        return await asyncio.wait_for(method(*args, **kwargs), timeout=timeout)

    return wrapper


class MCPClientManager:
    """Manages a single long-lived MCP session (SSE or stdio) and cached tools."""

    def __init__(self) -> None:
        self._session: ClientSession | None = None
        self._tools: list[StructuredTool] = []
        self._transport_cm: AbstractAsyncContextManager | None = None
        self._session_cm: AbstractAsyncContextManager | None = None

    async def connect(self, allowed_tools: set[str] | None = None) -> None:
        """Open the transport, initialize the session, and load tools.

        Raises an exception if the connection or tool loading fails, causing
        the application to exit during startup.
        """
        mode = settings.mcp_server_mode
        connect_timeout = settings.mcp_connect_timeout
        call_timeout = settings.mcp_call_timeout

        try:
            if mode == "stdio":
                command = [part.strip() for part in settings.mcp_server_command.split(",") if part.strip()]
                logger.info("Starting local MCP subprocess: %s", " ".join(command))
                self._transport_cm = stdio_client(
                    StdioServerParameters(
                        command=command[0],
                        args=command[1:],
                        env=os.environ.copy(),
                    )
                )
            else:
                url = settings.mcp_server_url
                logger.info("Connecting to remote MCP server at %s", url)
                self._transport_cm = sse_client(url=url, timeout=connect_timeout)

            read, write = await self._transport_cm.__aenter__()

            self._session_cm = ClientSession(read, write)
            self._session = await self._session_cm.__aenter__()

            await asyncio.wait_for(
                self._session.initialize(), timeout=connect_timeout
            )

            # Wrap session methods with timeouts.
            self._session.call_tool = _wrap_with_timeout(
                self._session.call_tool, call_timeout
            )
            self._session.list_tools = _wrap_with_timeout(
                self._session.list_tools, call_timeout
            )

            self._tools = await load_mcp_tools(
                self._session, allowed_tools=allowed_tools
            )
            logger.info(
                "Loaded %d MCP tools: %s",
                len(self._tools),
                [t.name for t in self._tools],
            )
        except Exception:
            # Clean up partially opened resources before re-raising.
            await self.disconnect()
            raise

    async def disconnect(self) -> None:
        """Close the session and transport."""
        logger.info("Disconnecting from MCP server")

        if self._session_cm is not None:
            try:
                await self._session_cm.__aexit__(None, None, None)
            except Exception as exc:
                logger.warning("Error closing MCP session: %s", exc)
            finally:
                self._session_cm = None
                self._session = None

        if self._transport_cm is not None:
            try:
                await self._transport_cm.__aexit__(None, None, None)
            except Exception as exc:
                logger.warning("Error closing MCP transport: %s", exc)
            finally:
                self._transport_cm = None

        self._tools = []

    def get_tools(self) -> list[StructuredTool]:
        """Return the cached MCP tools.

        Raises RuntimeError if the manager has not been connected.
        """
        if self._session is None or not self._tools:
            raise RuntimeError("MCP client is not connected")
        return self._tools.copy()

    def is_connected(self) -> bool:
        """Return True if a session is currently active."""
        return self._session is not None and bool(self._tools)


# Global singleton
mcp_manager = MCPClientManager()
