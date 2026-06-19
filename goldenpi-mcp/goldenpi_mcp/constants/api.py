"""GoldenPi API endpoint, header, and payload-key constants."""

from __future__ import annotations

# ---------------------------------------------------------------------------
# Endpoints
# ---------------------------------------------------------------------------
AUTH_HANDSHAKE_PATH = "/v0/auth/handshake"
BONDS_LIST_PATH = "/v0/bonds/list"
BONDS_SEARCH_PATH = "/v0/bonds/search"

# Bond detail endpoints
BONDS_OVERVIEW_PATH = "/v0/bonds/overview"
BONDS_ISSUER_DETAILS_PATH = "/v0/bonds/issuer/details"
BONDS_CASH_FLOW_PATH = "/v0/bonds/cash-flow"
BONDS_SIMILAR_SECONDARY_PATH = "/v0/bonds/similar-bonds/secondary-bonds"
BONDS_INSTRUMENTS_RESEARCH_DATA_PATH = "/v0/bonds/instruments-research-data"

# Default extra-params requested by the bond-details overview call
BOND_OVERVIEW_EXTRA_PARAMS = [
    "ratingDates",
    "currentYield",
    "couponType",
    "securityName",
    "issuerMarketingTitle",
    "isinMarketingTitle",
]

# Default extra-params requested by the similar-bonds call
SIMILAR_BONDS_EXTRA_PARAMS = [
    "issuerLogoPath",
    "settlementAmount",
    "pipFreq",
    "sortedCreditRating",
    "sortedCrAndOutlook",
    "gpiId",
    "assetClass",
]

# Default extra-params requested by the same-issuer list call
SAME_ISSUER_EXTRA_PARAMS = [
    "isin",
    "issuerId",
    "lockinMonths",
    "discountPrice",
    "ipoOpenDate",
    "sgbStatus",
    "minLotSize",
]

# ---------------------------------------------------------------------------
# Headers
# ---------------------------------------------------------------------------
HEADER_CONTENT_TYPE = "Content-Type"
HEADER_CLIENT_TOKEN = "x-gpi-client-token"
HEADER_DEPOSITORY_ID = "x-gpi-client-depositoryid"

CONTENT_TYPE_JSON = "application/json"

# ---------------------------------------------------------------------------
# JSON payload / response keys
# ---------------------------------------------------------------------------
AUTH_TOKEN = "authToken"
BONDS_LIST_FILTERS = "bondsListFilters"
DATA = "data"
DESCRIPTION = "description"
DOWNLOAD_AS = "downloadAs"
ERRORS = "errors"
EXIT_DATE = "exitDate"
EXTRA_PARAMS = "extraParams"
FILTERED_COUNT = "filteredCount"
FILTERS = "filters"
GPI_ID = "gpiId"
INCLUDE_EXTRA_PARAMS = "includeExtraParamsInResult"
INCLUDE_MARKETING_DETAILS = "includeMarketingDetails"
INCLUDE_OFFER_DETAIL = "includeOfferDetail"
INST_LIST = "instList"
ISIN = "isin"
ISINS = "isins"
ISSUER_ID = "issuerId"
LIMIT = "limit"
MIN_NUM_OF_SIMILAR_BONDS = "minNumOfSimilarBonds"
OFFSET = "offset"
PARTNER_ID = "partnerId"
PARENT_DOMAIN = "parentDomain"
SEARCH_FILTER = "searchFilter"
SORT_BY = "sortBy"
STATUS = "status"
TILL_MATURITY = "tillMaturity"
TITLE = "title"
TOTAL_COUNT = "totalCount"
UNITS = "units"

# ---------------------------------------------------------------------------
# Auth error detection
# ---------------------------------------------------------------------------
AUTH_ERROR_FRAGMENTS = frozenset(
    {
        "token",
        "auth",
        "depository",
        "header",
        "unauthorized",
        "forbidden",
    }
)

# ---------------------------------------------------------------------------
# Normalized response wrapper keys
# ---------------------------------------------------------------------------
BONDS = "bonds"
COUNT = "count"
ERROR = "error"
HAS_MORE = "hasMore"
MESSAGE = "message"
DETAILS = "details"
