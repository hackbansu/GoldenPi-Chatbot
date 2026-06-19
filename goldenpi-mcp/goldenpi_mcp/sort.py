"""Sort option mapping for GoldenPi bond APIs.

Source: chunk-TY4FESDA.js from the GoldenPi frontend bundles.
"""

from __future__ import annotations

from typing import Any

SORT_OPTIONS: dict[str, dict[str, str]] = {
    "investment-high-to-low": {"key": "settlementAmount", "type": "desc"},
    "investment-low-to-high": {"key": "settlementAmount", "type": "asc"},
    "safety-high-to-low": {"key": "ratingIndex", "type": "asc"},
    "safety-low-to-high": {"key": "ratingIndex", "type": "desc"},
    "yield-high-to-low": {"key": "ytmc", "type": "desc"},
    "yield-low-to-high": {"key": "ytmc", "type": "asc"},
    "tenure-high-to-low": {"key": "tenureMonth", "type": "desc"},
    "tenure-low-to-high": {"key": "tenureMonth", "type": "asc"},
}

DEFAULT_SORT = "yield-high-to-low"


def get_sort_by(sort_by: str | None) -> dict[str, str]:
    """Return the API sort object for a UI sort slug.

    Args:
        sort_by: One of the supported sort slugs. Defaults to ``yield-high-to-low``.

    Returns:
        A dict with ``key`` and ``type`` as expected by the GoldenPi API.

    Raises:
        ValueError: If the provided sort slug is not supported.
    """
    key = sort_by or DEFAULT_SORT
    if key not in SORT_OPTIONS:
        supported = ", ".join(SORT_OPTIONS)
        raise ValueError(f"Invalid sort_by '{sort_by}'. Supported: {supported}")
    return SORT_OPTIONS[key]


def validate_sort_by(sort_by: str | None) -> str:
    """Validate and normalize a sort slug.

    Returns the default slug if ``sort_by`` is ``None`` or empty.
    """
    key = sort_by or DEFAULT_SORT
    if key not in SORT_OPTIONS:
        supported = ", ".join(SORT_OPTIONS)
        raise ValueError(f"Invalid sort_by '{sort_by}'. Supported: {supported}")
    return key


def sort_choices() -> list[str]:
    """Return the list of supported sort slugs."""
    return list(SORT_OPTIONS.keys())
