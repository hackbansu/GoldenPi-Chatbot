"""Shared helpers used by the GoldenPi MCP tools."""

from __future__ import annotations

import functools
from contextlib import asynccontextmanager
from typing import Annotated, Any

from pydantic import Field

from ..client import GoldenPiClient, GoldenPiError
from ..constants import api as API
from ..constants import config as CFG
from ..constants.filters import PARAM_DESCRIPTIONS as DESC


@asynccontextmanager
async def api_client():
    """Yield a GoldenPi API client and ensure it is closed."""
    client_instance = GoldenPiClient()
    try:
        yield client_instance
    finally:
        await client_instance.close()


def handle_goldenpi_error(fn: Any) -> Any:
    """Decorator that converts GoldenPiError into a tool error response."""

    @functools.wraps(fn)
    async def wrapper(*args: Any, **kwargs: Any) -> dict[str, Any]:
        try:
            return await fn(*args, **kwargs)
        except GoldenPiError as exc:
            return error_response(exc)

    return wrapper


def error_response(exc: GoldenPiError) -> dict[str, Any]:
    """Return a consistent error payload for tool failures."""
    return {
        API.ERROR: True,
        API.STATUS: exc.status,
        API.MESSAGE: str(exc),
        API.DETAILS: exc.body,
    }


def limit_field(default: int = CFG.DEFAULT_LIMIT) -> Any:
    """Reusable ``limit`` parameter field."""
    return Annotated[
        int,
        Field(
            ge=CFG.MIN_LIMIT,
            le=CFG.MAX_LIMIT,
            default=default,
            description=DESC["limit"],
        ),
    ]


def offset_field(default: int = CFG.DEFAULT_OFFSET) -> Any:
    """Reusable ``offset`` parameter field."""
    return Annotated[
        int,
        Field(
            ge=1,
            default=default,
            description=DESC["offset"],
        ),
    ]


def sort_by_field(sort_type: type[Any], default: str) -> Any:
    """Reusable ``sort_by`` parameter field."""
    return Annotated[
        sort_type,
        Field(
            default=default,
            description=DESC["sort_by"],
        ),
    ]
