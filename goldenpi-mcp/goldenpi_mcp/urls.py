"""URL builders for GoldenPi web pages."""

from __future__ import annotations

import re
from typing import Any

_SLUG_RE = re.compile(r"[^a-z0-9]+")


def slugify(raw: str) -> str:
    """Normalize a display name into a URL path segment.

    Rules:
    - Lowercase
    - Remove apostrophes
    - Replace any run of non-alphanumeric characters with a single '-'
    - Collapse multiple consecutive '-' and trim leading/trailing '-'
    """
    text = raw.lower().replace("'", "").replace("’", "")
    text = _SLUG_RE.sub("-", text)
    return text.strip("-")


def build_bond_url(bond: dict[str, Any]) -> str | None:
    """Return the canonical goldenpi.com URL for a bond dict.

    - NCD-IPO: https://goldenpi.com/bond-ipo/<gpiId>/<slug>
    - Everything else: https://goldenpi.com/bonds/<isin>/<slug>
    """
    asset_class = (bond.get("assetClass") or "").upper()
    name = bond.get("name") or ""
    slug = slugify(name)

    if asset_class == "NCD-IPO":
        gpi_id = bond.get("gpiId")
        if not gpi_id:
            return None
        if not slug:
            slug = slugify(str(gpi_id))
        return f"https://goldenpi.com/bond-ipo/{gpi_id}/{slug}"

    isin = bond.get("isin")
    if not isin:
        return None
    if not slug:
        fallback = bond.get("gpiId") or isin
        slug = slugify(str(fallback))
    return f"https://goldenpi.com/bonds/{isin}/{slug}"
