"""Filter mapping tables, keys, and parameter descriptions.

These constants map user-facing MCP parameter values to the keys and values
expected by GoldenPi's ``bondsListFilters.filters`` object.
"""

from __future__ import annotations

from typing import Any

# ---------------------------------------------------------------------------
# Asset class constants
# ---------------------------------------------------------------------------
ASSET_NCD = "NCD"
ASSET_NCD_IPO = "NCD-IPO"
ASSET_GSEC = "GSEC"
ASSET_SDL = "SDL"
ASSET_CGTB = "CGTB"
ASSET_SGB_IPO = "SGB-IPO"

DEFAULT_ASSET_CLASSES: list[str] = [ASSET_NCD, ASSET_NCD_IPO]
EXTENDED_ASSET_CLASSES: list[str] = [ASSET_NCD, ASSET_NCD_IPO, ASSET_GSEC, ASSET_SDL]

# ---------------------------------------------------------------------------
# Filter keys used inside bondsListFilters.filters
# ---------------------------------------------------------------------------
KEY_ASSET_CLASS = "assetClass"
KEY_BOND_PRICE_LEVEL = "bondPriceLevel"
KEY_BTIER_CATEGORY = "bTierCategory"
KEY_CALL_OPTION = "callOption"
KEY_DEBT_TYPE = "debtType"
KEY_DP_LISTED = "dpListed"
KEY_FACE_VALUE = "faceValue"
KEY_HUF_TAX_EXEMPTION = "hufTaxExemption"
KEY_INDUSTRY_CATEG = "industryCateg"
KEY_LISTED = "listed"
KEY_NRI_ELIGIBLE = "nriEligible"
KEY_OFFER_TYPE = "offerType"
KEY_PERPETUAL_BOND = "perpetualBond"
KEY_PIP_FREQ = "pipFreq"
KEY_PLEDGE_FOR_FNO = "pledgeForFno"
KEY_RATING_INDEX = "ratingIndex"
KEY_SECURED = "secured"
KEY_SETTLEMENT_AMOUNT = "settlementAmount"
KEY_SPOTLIGHT = "spotlight"
KEY_TAXABLE = "taxable"
KEY_TENURE_MONTH = "tenureMonth"
KEY_YTMC = "ytmc"

# Filter keys whose values are exactly two-element [min, max] ranges.
RANGE_FILTER_KEYS = frozenset(
    {
        KEY_YTMC,
        KEY_SETTLEMENT_AMOUNT,
        KEY_TENURE_MONTH,
        KEY_FACE_VALUE,
    }
)

# Sentinel value used by the API to mean "unbounded" in ranges.
UNBOUNDED = -1

# ---------------------------------------------------------------------------
# Credit rating mapping (UI slug -> API ratingIndex values)
# ---------------------------------------------------------------------------
CREDIT_RATING_MAP: dict[str, list[int]] = {
    "aaa": [1],
    "aa": [2],
    "a": [3, 4],
    "sovereign": [-1],
}

# ---------------------------------------------------------------------------
# Payment frequency mapping (UI slug -> API pipFreq integer)
# ---------------------------------------------------------------------------
PAYMENT_FREQUENCY_MAP: dict[str, int] = {
    "annual": 1,
    "half-yearly": 2,
    "thrice-yearly": 3,
    "quarterly": 4,
    "monthly": 12,
    "on-maturity": 0,
}

# ---------------------------------------------------------------------------
# Issuer type mapping (UI slug -> API industryCateg values)
# ---------------------------------------------------------------------------
ISSUER_TYPE_MAP: dict[str, list[str]] = {
    "nbfc": ["NBFC"],
    "corporate": ["Corporate"],
    "psu": ["PSU Tax Free", "PSU Taxable"],
    "psb": ["Public Sector Bank"],
    "bank": ["Private Sector Bank"],
    "government": ["State Govt Backed"],
    "gsec": ["GOI"],
    "sdl": ["State Government"],
    "rbi": ["Sovereign"],
}

# Issuer types that automatically add GSEC/SDL to the asset class list.
GOVERNMENT_ISSUER_TYPES = frozenset({"gsec", "sdl"})

# ---------------------------------------------------------------------------
# Tenure presets (UI slug -> [min_months, max_months])
# ---------------------------------------------------------------------------
TENURE_PRESET_MAP: dict[str, list[int]] = {
    "less-than-1y": [UNBOUNDED, 12],
    "1-5y": [12, 59],
    "5-10y": [60, 119],
    "more-than-10y": [119, UNBOUNDED],
    "short-term-3y": [UNBOUNDED, 36],
}

# ---------------------------------------------------------------------------
# Face value mapping (UI slug -> [min, max])
# ---------------------------------------------------------------------------
FACE_VALUE_MAP: dict[str, list[int]] = {
    "1000": [1000, 1000],
    "10000": [10000, 10000],
    "100000": [100000, 100000],
    "200000": [200000, 200000],
    "1000000": [1000000, 1000000],
    "above-10-lacs": [1000000, UNBOUNDED],
}

# ---------------------------------------------------------------------------
# Bond price level mapping (UI slug -> API bondPriceLevel values)
# ---------------------------------------------------------------------------
BOND_PRICE_LEVEL_MAP: dict[str, list[int]] = {
    "discount": [-1],
    "par": [0],
    "premium": [1],
}

# ---------------------------------------------------------------------------
# Bank bond tier mapping (UI slug -> API bTierCategory values)
# ---------------------------------------------------------------------------
BANK_BOND_TIER_MAP: dict[str, list[str]] = {
    "tier_i": ["I", "I & II"],
    "tier_ii": ["II"],
    "tier_iii": ["III"],
}

# ---------------------------------------------------------------------------
# Seniority mapping (UI slug -> API debtType values)
# ---------------------------------------------------------------------------
SENIORITY_MAP: dict[str, list[str]] = {
    "senior": ["SENIOR"],
    "subordinate": ["SUBORDINATE"],
}

# ---------------------------------------------------------------------------
# Depository listing mapping (UI slug -> API dpListed values)
# ---------------------------------------------------------------------------
DEPOSITORY_LISTING_MAP: dict[str, list[str]] = {
    "nsdl": ["NSDL"],
    "cdsl": ["CDSL"],
    "both": ["BOTH"],
}

# ---------------------------------------------------------------------------
# Issuer mode / offer type mapping (UI slug -> API offerType values)
# ---------------------------------------------------------------------------
ISSUER_MODE_MAP: dict[str, list[str]] = {
    "public": ["Public Placement"],
    "private": ["Private Placement"],
}

# ---------------------------------------------------------------------------
# Investment purpose slugs
# ---------------------------------------------------------------------------
INVESTMENT_PURPOSE_FIXED_REGULAR_INCOME = "fixed-regular-income"
INVESTMENT_PURPOSE_TAX_FREE_INVESTMENT = "tax-free-investment"
INVESTMENT_PURPOSE_SAVE_CAPITAL_GAIN = "save-capital-gain"
INVESTMENT_PURPOSE_PLEDGE_FOR_FNO = "pledge-for-fno"
INVESTMENT_PURPOSE_FOR_NRI = "for-nri"
INVESTMENT_PURPOSE_PARK_SURPLUS_CAPITAL = "park-surplus-capital"
INVESTMENT_PURPOSE_INVEST_SHORT_TIME = "invest-short-time"
INVESTMENT_PURPOSE_TAX_EXEMPTION = "tax-exemption"
INVESTMENT_PURPOSE_HIGHEST_SAFETY = "highest-safety"
INVESTMENT_PURPOSE_SGB_IPO_BONDS = "sgb-ipo-bonds"

# Simple investment-purpose presets that can be applied as static filter patches.
# ``highest-safety`` is handled separately because it depends on existing asset classes.
INVESTMENT_PURPOSE_PRESETS: dict[str, dict[str, Any]] = {
    INVESTMENT_PURPOSE_FIXED_REGULAR_INCOME: {
        KEY_PIP_FREQ: [1, 2, 4, 12],
        KEY_TAXABLE: [1],
        KEY_ASSET_CLASS: [ASSET_NCD, ASSET_NCD_IPO],
        KEY_YTMC: [5.5, UNBOUNDED],
    },
    INVESTMENT_PURPOSE_TAX_FREE_INVESTMENT: {KEY_TAXABLE: [0]},
    INVESTMENT_PURPOSE_SAVE_CAPITAL_GAIN: {KEY_ASSET_CLASS: [ASSET_CGTB]},
    INVESTMENT_PURPOSE_PLEDGE_FOR_FNO: {KEY_PLEDGE_FOR_FNO: [1]},
    INVESTMENT_PURPOSE_FOR_NRI: {KEY_NRI_ELIGIBLE: [1]},
    INVESTMENT_PURPOSE_PARK_SURPLUS_CAPITAL: {KEY_TENURE_MONTH: [UNBOUNDED, 24]},
    INVESTMENT_PURPOSE_INVEST_SHORT_TIME: {KEY_TENURE_MONTH: [UNBOUNDED, 36]},
    INVESTMENT_PURPOSE_TAX_EXEMPTION: {KEY_HUF_TAX_EXEMPTION: [1]},
    INVESTMENT_PURPOSE_SGB_IPO_BONDS: {KEY_ASSET_CLASS: [ASSET_SGB_IPO]},
}

# ---------------------------------------------------------------------------
# Boolean flag configuration
# ---------------------------------------------------------------------------
# Each tuple is (param_name, filter_key, value_when_true).
BOOLEAN_FLAGS: list[tuple[str, str, list[Any]]] = [
    ("nri_eligible_only", KEY_NRI_ELIGIBLE, [1]),
    ("secured_only", KEY_SECURED, [1]),
    ("unsecured_only", KEY_SECURED, [0]),
    ("perpetual_only", KEY_PERPETUAL_BOND, [1]),
    ("non_perpetual_only", KEY_PERPETUAL_BOND, [0]),
    ("call_option_only", KEY_CALL_OPTION, [1]),
    ("no_call_option_only", KEY_CALL_OPTION, [0]),
    ("pledge_for_fno_only", KEY_PLEDGE_FOR_FNO, [1]),
    ("huf_tax_exemption_only", KEY_HUF_TAX_EXEMPTION, [1]),
    ("spotlight_only", KEY_SPOTLIGHT, [1]),
]

# ---------------------------------------------------------------------------
# Tool parameter descriptions
# ---------------------------------------------------------------------------
PARAM_DESCRIPTIONS = {
    "sort_by": "How to sort results. Default: highest yield first.",
    "limit": "Number of bonds to return per page. Range: 1–50.",
    "offset": "1-based page number. Use 1 for the first page, 2 for the second, etc.",
    "asset_classes": "Bond instrument types to include. Defaults to active corporate bonds (NCD, NCD-IPO) if omitted.",
    "credit_ratings": "Credit rating buckets. 'sovereign' matches government securities such as G-Sec and SDL.",
    "min_yield": "Minimum yield-to-maturity/call (YTMC) in percent, e.g. 8.5.",
    "max_yield": "Maximum YTMC in percent. Omit for no upper bound.",
    "min_investment_inr": "Minimum settlement amount per lot in Indian Rupees.",
    "max_investment_inr": "Maximum settlement amount per lot in Indian Rupees. Omit for no upper bound.",
    "payment_frequencies": "Interest payout frequencies. 'on-maturity' means cumulative/compound interest paid at maturity.",
    "issuer_types": "Issuer categories. Selecting 'gsec' or 'sdl' also enables the corresponding government asset classes.",
    "min_tenure_months": "Minimum remaining tenure in whole months. Ignored if tenure_preset is set.",
    "max_tenure_months": "Maximum remaining tenure in whole months. Ignored if tenure_preset is set.",
    "tenure_preset": "Convenience preset for remaining tenure. Overrides min_tenure_months/max_tenure_months when set.",
    "investment_purpose": "Strategy preset that applies multiple filters at once. Examples: 'highest-safety', 'tax-free-investment', 'invest-short-time'.",
    "tax_free_only": "Show only tax-free bonds. Mutually exclusive with taxable_only.",
    "taxable_only": "Show only taxable bonds. Mutually exclusive with tax_free_only.",
    "nri_eligible_only": "Show only bonds eligible for investment by NRIs.",
    "secured_only": "Show only secured bonds. Mutually exclusive with unsecured_only.",
    "unsecured_only": "Show only unsecured bonds. Mutually exclusive with secured_only.",
    "perpetual_only": "Show only perpetual bonds. Mutually exclusive with non_perpetual_only.",
    "non_perpetual_only": "Show only non-perpetual bonds. Mutually exclusive with perpetual_only.",
    "call_option_only": "Show only bonds that have a call option. Mutually exclusive with no_call_option_only.",
    "no_call_option_only": "Show only bonds without a call option. Mutually exclusive with call_option_only.",
    "issuer_mode": "Filter by public placement or private placement issuance.",
    "face_values": "Face value buckets. Multiple selections are combined into a single range.",
    "bond_price_level": "Filter by whether the bond trades at discount, par, or premium to face value.",
    "bank_bond_tier": "Bank bond tier category. Only relevant for bank issuer bonds.",
    "seniority": "Seniority in the capital structure: senior or subordinate.",
    "depository_listing": "Depository where the bond is listed: NSDL, CDSL, or both.",
    "pledge_for_fno_only": "Show only bonds accepted as pledge for F&O margin.",
    "huf_tax_exemption_only": "Show only bonds that offer HUF tax exemption.",
    "spotlight_only": "Show only featured/spotlight bonds.",
    "listed": "Override the default listing filter. [1] = active secondary-market deals, [0] = primary/IPO, [0,1] = both. If omitted, the server chooses automatically based on other filters.",
    "include_marketing_details": "Include featured/UTSAV campaign metadata in the response.",
    "search_filter": "Free-text search query: bond name, issuer name, or ISIN. Must be at least 2 characters.",
}
