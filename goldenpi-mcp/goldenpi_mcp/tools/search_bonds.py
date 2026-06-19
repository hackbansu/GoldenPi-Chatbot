"""goldenpi_search_bonds tool implementation."""

from __future__ import annotations

from typing import Annotated

from pydantic import Field

from ..constants import config as CFG
from ..constants.filters import PARAM_DESCRIPTIONS as DESC
from ..normalize import normalize_search_response
from ..schemas import SearchBondsResponse
from ..sort import get_sort_by
from ..types import SortBySearch
from ._shared import api_client, handle_goldenpi_error, limit_field, offset_field, sort_by_field
from . import mcp


@mcp.tool()
@handle_goldenpi_error
async def goldenpi_search_bonds(
    search_filter: Annotated[
        str,
        Field(min_length=2, description=DESC["search_filter"]),
    ],
    sort_by: sort_by_field(SortBySearch, "yield-high-to-low") = "yield-high-to-low",
    limit: limit_field() = CFG.DEFAULT_LIMIT,
    offset: offset_field() = CFG.DEFAULT_OFFSET,
) -> SearchBondsResponse:
    """Free-text search across bonds/FDs/IPOs via POST /v0/bonds/search.

    Use this tool when the user provides a text query such as "HDFC",
    "Bajaj Finance", or an ISIN. Minimum query length is 2 characters.
    """
    sort_obj = get_sort_by(sort_by)
    async with api_client() as client:
        response = await client.search_bonds(
            search_filter=search_filter.strip(),
            sort_by=sort_obj,
            limit=limit,
            offset=offset,
        )
        return normalize_search_response(response, limit)
