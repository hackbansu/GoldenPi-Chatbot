"""Friendly MCP parameters -> GoldenPi bondsListFilters.filters mapping.

Reverse-engineered from bond-list.module-RBRWVOBD.js and chunk-FIPTFEIU.js.
"""

from __future__ import annotations

from typing import Any

from .constants.filters import (
    ASSET_CGTB,
    ASSET_GSEC,
    ASSET_NCD,
    ASSET_NCD_IPO,
    ASSET_SDL,
    ASSET_SGB_IPO,
    BANK_BOND_TIER_MAP,
    BOND_PRICE_LEVEL_MAP,
    BOOLEAN_FLAGS,
    CREDIT_RATING_MAP,
    DEFAULT_ASSET_CLASSES,
    DEPOSITORY_LISTING_MAP,
    FACE_VALUE_MAP,
    GOVERNMENT_ISSUER_TYPES,
    INVESTMENT_PURPOSE_HIGHEST_SAFETY,
    INVESTMENT_PURPOSE_PRESETS,
    ISSUER_MODE_MAP,
    ISSUER_TYPE_MAP,
    KEY_ASSET_CLASS,
    KEY_BTIER_CATEGORY,
    KEY_BOND_PRICE_LEVEL,
    KEY_CALL_OPTION,
    KEY_DEBT_TYPE,
    KEY_DP_LISTED,
    KEY_FACE_VALUE,
    KEY_HUF_TAX_EXEMPTION,
    KEY_INDUSTRY_CATEG,
    KEY_LISTED,
    KEY_NRI_ELIGIBLE,
    KEY_OFFER_TYPE,
    KEY_PERPETUAL_BOND,
    KEY_PIP_FREQ,
    KEY_PLEDGE_FOR_FNO,
    KEY_RATING_INDEX,
    KEY_SECURED,
    KEY_SETTLEMENT_AMOUNT,
    KEY_SPOTLIGHT,
    KEY_TAXABLE,
    KEY_TENURE_MONTH,
    KEY_YTMC,
    PAYMENT_FREQUENCY_MAP,
    RANGE_FILTER_KEYS,
    SENIORITY_MAP,
    TENURE_PRESET_MAP,
    UNBOUNDED,
)


def _to_range(
    min_val: float | int | None,
    max_val: float | int | None,
    inclusive_default: float | int = UNBOUNDED,
) -> list[float | int]:
    """Build a [min, max] range where UNBOUNDED means unbounded."""
    return [
        min_val if min_val is not None else inclusive_default,
        max_val if max_val is not None else inclusive_default,
    ]


def _apply_credit_rating(filters: dict[str, Any], values: list[str] | None) -> None:
    if not values:
        return
    rating_index: list[int] = []
    for v in values:
        for slug, indices in CREDIT_RATING_MAP.items():
            if v.lower() == slug:
                rating_index.extend(indices)
                break
    if rating_index:
        filters[KEY_RATING_INDEX] = rating_index


def _apply_yield(
    filters: dict[str, Any], min_yield: float | None, max_yield: float | None
) -> None:
    if min_yield is None and max_yield is None:
        return
    filters[KEY_YTMC] = _to_range(min_yield, max_yield)


def _apply_investment_amount(
    filters: dict[str, Any], min_investment: float | None, max_investment: float | None
) -> None:
    if min_investment is None and max_investment is None:
        return
    filters[KEY_SETTLEMENT_AMOUNT] = _to_range(min_investment, max_investment)


def _apply_payment_frequencies(filters: dict[str, Any], values: list[str] | None) -> None:
    if not values:
        return
    pip_freq: list[int] = []
    for v in values:
        v = v.lower()
        if v in PAYMENT_FREQUENCY_MAP:
            pip_freq.append(PAYMENT_FREQUENCY_MAP[v])
    if pip_freq:
        filters[KEY_PIP_FREQ] = pip_freq


def _apply_issuer_types(filters: dict[str, Any], values: list[str] | None) -> None:
    if not values:
        return
    industry: list[str] = []
    asset_classes: list[str] = filters.get(KEY_ASSET_CLASS, [])
    for v in values:
        v = v.lower()
        if v in ISSUER_TYPE_MAP:
            industry.extend(ISSUER_TYPE_MAP[v])
        if v in GOVERNMENT_ISSUER_TYPES:
            implied_asset = ASSET_GSEC if v == "gsec" else ASSET_SDL
            if implied_asset not in asset_classes:
                asset_classes.append(implied_asset)
    if industry:
        filters[KEY_INDUSTRY_CATEG] = industry
    if asset_classes:
        filters[KEY_ASSET_CLASS] = asset_classes


def _apply_tenure(
    filters: dict[str, Any],
    min_months: int | None,
    max_months: int | None,
    preset: str | None,
) -> None:
    if preset:
        preset_lower = preset.lower()
        if preset_lower in TENURE_PRESET_MAP:
            filters[KEY_TENURE_MONTH] = TENURE_PRESET_MAP[preset_lower]
        return

    if min_months is None and max_months is None:
        return
    filters[KEY_TENURE_MONTH] = _to_range(min_months, max_months)


def _apply_investment_purpose(filters: dict[str, Any], purpose: str | None) -> None:
    if not purpose:
        return
    purpose = purpose.lower()

    if purpose in INVESTMENT_PURPOSE_PRESETS:
        filters.update(INVESTMENT_PURPOSE_PRESETS[purpose])
        return

    if purpose == INVESTMENT_PURPOSE_HIGHEST_SAFETY:
        # When GSEC/SDL are enabled, allow sovereign-safety ratings.
        # Otherwise default to AAA only.
        asset_classes = filters.get(KEY_ASSET_CLASS, [])
        if any(a in asset_classes for a in (ASSET_GSEC, ASSET_SDL)):
            filters[KEY_RATING_INDEX] = [-1]
        else:
            filters[KEY_RATING_INDEX] = [1]


def _apply_face_values(filters: dict[str, Any], values: list[str] | None) -> None:
    if not values:
        return
    face_value_ranges: list[list[int]] = []
    for v in values:
        v = v.lower()
        if v in FACE_VALUE_MAP:
            face_value_ranges.append(FACE_VALUE_MAP[v])
    if face_value_ranges:
        # GoldenPi supports faceValue as a single [min, max] range.
        # When multiple discrete values are selected, approximate with the union range.
        mins = [r[0] for r in face_value_ranges]
        maxs = [r[1] for r in face_value_ranges]
        upper = UNBOUNDED if any(m == UNBOUNDED for m in maxs) else max(maxs)
        filters[KEY_FACE_VALUE] = [min(mins), upper]


def _apply_simple_map(
    filters: dict[str, Any],
    value: str | None,
    mapping: dict[str, Any],
    target_key: str,
) -> None:
    """Apply a one-to-one slug mapping to a filter key if value is provided."""
    if not value:
        return
    v = value.lower()
    if v in mapping:
        filters[target_key] = mapping[v]


def _apply_boolean_flags(filters: dict[str, Any], params: dict[str, Any]) -> None:
    for param_name, filter_key, value_when_true in BOOLEAN_FLAGS:
        if params.get(param_name, False):
            filters[filter_key] = value_when_true


def _is_sovereign_filter_active(filters: dict[str, Any]) -> bool:
    """Detect filters that should trigger listed=[0,1] in the frontend."""
    rating = filters.get(KEY_RATING_INDEX, [])
    if -1 in rating:
        return True
    industry = filters.get(KEY_INDUSTRY_CATEG, [])
    if any(i in industry for i in ("GOI", "State Government", "Sovereign")):
        return True
    asset_class = filters.get(KEY_ASSET_CLASS, [])
    if any(a in asset_class for a in (ASSET_GSEC, ASSET_SDL, ASSET_SGB_IPO)):
        return True
    return False


def build_filters(params: dict[str, Any]) -> dict[str, Any]:
    """Convert friendly MCP parameters into GoldenPi's ``bondsListFilters.filters`` dict.

    Args:
        params: Dictionary of validated tool arguments.

    Returns:
        A dict ready to be placed under ``bondsListFilters.filters``.
    """
    filters: dict[str, Any] = {}

    # Asset class baseline
    asset_classes = params.get("asset_classes") or DEFAULT_ASSET_CLASSES
    filters[KEY_ASSET_CLASS] = list(asset_classes)

    # Preset filters
    _apply_investment_purpose(filters, params.get("investment_purpose"))

    # After preset may have set asset classes, re-normalize if user also passed explicit asset_classes
    if params.get("asset_classes"):
        filters[KEY_ASSET_CLASS] = list(params["asset_classes"])

    # Simple filters
    _apply_credit_rating(filters, params.get("credit_ratings"))
    _apply_yield(filters, params.get("min_yield"), params.get("max_yield"))
    _apply_investment_amount(
        filters, params.get("min_investment_inr"), params.get("max_investment_inr")
    )
    _apply_payment_frequencies(filters, params.get("payment_frequencies"))
    _apply_issuer_types(filters, params.get("issuer_types"))
    _apply_tenure(
        filters,
        params.get("min_tenure_months"),
        params.get("max_tenure_months"),
        params.get("tenure_preset"),
    )

    # Taxability flags (mutually exclusive)
    tax_free = params.get("tax_free_only", False)
    taxable_only = params.get("taxable_only", False)
    if tax_free and taxable_only:
        raise ValueError("Cannot set both tax_free_only and taxable_only")
    if tax_free:
        filters[KEY_TAXABLE] = [0]
    elif taxable_only:
        filters[KEY_TAXABLE] = [1]

    # Other boolean flags
    _apply_boolean_flags(filters, params)

    # Advanced filters
    _apply_simple_map(
        filters, params.get("issuer_mode"), ISSUER_MODE_MAP, KEY_OFFER_TYPE
    )
    _apply_face_values(filters, params.get("face_values"))
    _apply_simple_map(
        filters,
        params.get("bond_price_level"),
        BOND_PRICE_LEVEL_MAP,
        KEY_BOND_PRICE_LEVEL,
    )
    _apply_simple_map(
        filters,
        params.get("bank_bond_tier"),
        BANK_BOND_TIER_MAP,
        KEY_BTIER_CATEGORY,
    )
    _apply_simple_map(
        filters, params.get("seniority"), SENIORITY_MAP, KEY_DEBT_TYPE
    )
    _apply_simple_map(
        filters,
        params.get("depository_listing"),
        DEPOSITORY_LISTING_MAP,
        KEY_DP_LISTED,
    )

    # Listed filter logic
    if params.get("listed") is not None:
        filters[KEY_LISTED] = sorted(set(params["listed"]))
    elif _is_sovereign_filter_active(filters):
        filters[KEY_LISTED] = [0, 1]
    else:
        # Frontend entity service forces listed=[1] for active deals unless CGTB
        asset_class = filters.get(KEY_ASSET_CLASS, [])
        if asset_class and asset_class[0] == ASSET_CGTB:
            filters[KEY_LISTED] = [0]
        else:
            filters[KEY_LISTED] = [1]

    # Clean up empty lists / dedupe
    for key in list(filters.keys()):
        value = filters[key]
        if isinstance(value, list):
            if key not in RANGE_FILTER_KEYS:
                filters[key] = list(dict.fromkeys(value))
        if filters[key] in ([], None):
            del filters[key]

    return filters
