"""Response normalization helpers for GoldenPi bond APIs."""

from __future__ import annotations

from typing import Any

from .constants import api as API


def normalize_list_response(response: dict[str, Any], limit: int) -> dict[str, Any]:
    """Normalize the /v0/bonds/list response for MCP output.

    Returns every field from ``data.instList`` rows as-is, plus summary counts.
    """
    data = response.get(API.DATA, {})
    inst_list = data.get(API.INST_LIST, [])
    total_count = data.get(API.TOTAL_COUNT, 0)
    filtered_count = data.get(API.FILTERED_COUNT, 0)

    return {
        API.TOTAL_COUNT: total_count,
        API.FILTERED_COUNT: filtered_count,
        API.HAS_MORE: len(inst_list) >= limit,
        API.BONDS: inst_list,
    }


def normalize_search_response(response: dict[str, Any], limit: int) -> dict[str, Any]:
    """Normalize the /v0/bonds/search response for MCP output.

    The search endpoint may return results in one of three shapes:

    * ``{"data": [...]}`` – a list of bond summaries
    * ``{"data": {"count": n, "hasMore": bool, "bonds": [...]}}`` – a wrapped object
    * ``{"count": n, "hasMore": bool, "bonds": [...]}`` – results at the top level
    """
    data = response.get(API.DATA)
    if isinstance(data, dict):
        bonds = data.get(API.BONDS, [])
        count = data.get(API.COUNT, len(bonds))
        has_more = data.get(API.HAS_MORE, len(bonds) >= limit)
        return {
            API.COUNT: count,
            API.HAS_MORE: has_more,
            API.BONDS: bonds,
        }

    if isinstance(data, list):
        results = data
    elif API.BONDS in response:
        bonds = response.get(API.BONDS, [])
        count = response.get(API.COUNT, len(bonds))
        has_more = response.get(API.HAS_MORE, len(bonds) >= limit)
        return {
            API.COUNT: count,
            API.HAS_MORE: has_more,
            API.BONDS: bonds,
        }
    else:
        results = []

    return {
        API.COUNT: len(results),
        API.HAS_MORE: len(results) >= limit,
        API.BONDS: results,
    }
