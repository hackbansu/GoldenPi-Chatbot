"""MCP tool parameter type aliases.

These Literal types are used by FastMCP to generate constrained JSON schemas
for the tool parameters.
"""

from __future__ import annotations

from typing import Literal

SortByList = Literal[
    "investment-high-to-low",
    "investment-low-to-high",
    "safety-high-to-low",
    "safety-low-to-high",
    "yield-high-to-low",
    "yield-low-to-high",
    "tenure-high-to-low",
    "tenure-low-to-high",
]

SortBySearch = Literal[
    "yield-high-to-low",
    "yield-low-to-high",
]

AssetClass = Literal["NCD", "NCD-IPO", "GSEC", "SDL", "CGTB", "SGB-IPO"]
CreditRating = Literal["aaa", "aa", "a", "sovereign"]
PaymentFrequency = Literal["annual", "half-yearly", "quarterly", "monthly", "thrice-yearly", "on-maturity"]
IssuerType = Literal["nbfc", "corporate", "psu", "psb", "bank", "government", "gsec", "sdl", "rbi"]
TenurePreset = Literal["less-than-1y", "1-5y", "5-10y", "more-than-10y", "short-term-3y"]
InvestmentPurpose = Literal[
    "highest-safety",
    "fixed-regular-income",
    "tax-free-investment",
    "invest-short-time",
    "save-capital-gain",
    "pledge-for-fno",
    "for-nri",
    "park-surplus-capital",
    "tax-exemption",
    "sgb-ipo-bonds",
]
FaceValue = Literal["1000", "10000", "100000", "200000", "1000000", "above-10-lacs"]
BondPriceLevel = Literal["discount", "par", "premium"]
BankBondTier = Literal["tier_i", "tier_ii", "tier_iii"]
Seniority = Literal["senior", "subordinate"]
DepositoryListing = Literal["nsdl", "cdsl", "both"]
IssuerMode = Literal["public", "private"]
