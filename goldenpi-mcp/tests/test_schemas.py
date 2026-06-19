"""Tests for GoldenPi response schemas and tool output schemas."""

from __future__ import annotations

from typing import Any

import pytest

from goldenpi_mcp.normalize import normalize_list_response, normalize_search_response
from goldenpi_mcp.schemas import (
    Bond,
    CreditRatingEntry,
    ListBondsResponse,
    SearchBondsResponse,
    TenureSlab,
)
from goldenpi_mcp.server import mcp


@pytest.fixture
def list_api_response() -> dict[str, Any]:
    """Raw API response shape for POST /v0/bonds/list."""
    return {
        "meta": {"status": "success"},
        "data": {
            "instList": [
                {
                    "gpiId": "GPID107017",
                    "name": "AKARA CAPITAL",
                    "assetClass": "NCD",
                    "tenureDays": 689,
                    "settlementAmount": 30042.2181,
                    "issuerLogoPath": "https://example.com/logo.png",
                    "ytmc": 14,
                    "pipFreq": 12,
                    "customTags": "Regular Income, NBFC Corporate Bond",
                    "sortedCreditRating": [{"ICRA": "BBB"}],
                    "ipoCloseDate": None,
                    "ipoOpenDate": None,
                    "ipoEarlyClosureDate": None,
                    "nriEligible": 0,
                    "loanEligible": 0,
                    "maturityDate": "7-May-2028",
                    "callDate": None,
                    "isin": "INE08XP07480",
                    "coupon": 12.8,
                    "issuerId": "GPID102720",
                    "ytm": 14,
                    "ytc": None,
                    "callOrPutOption": "CALL",
                    "couponType": "FIXED",
                    "afterMarketOrder": 1,
                    "discountSlabs": None,
                    "tenureSlabs": [
                        {
                            "ytc": None,
                            "ytm": 13.5824,
                            "ytmc": 13.5824,
                            "price": 99.9947,
                            "minUnits": 3,
                            "minLotSize": 30000,
                            "tenureDate": "7-Jan-2027",
                            "tenureDays": 200,
                            "currentYield": 12.8007,
                            "earlyExitYield": 13.5868,
                            "settlementDate": "22-Jun-2026",
                            "accruedInterest": 157.8081,
                            "principalAmount": 29998.41,
                            "settlementAmount": 30156.2181,
                            "perUnitPrincipalAmount": 9999.47,
                        }
                    ],
                    "maxYield": "14.0000",
                    "lockinMonths": None,
                    "discountPrice": None,
                    "sgbStatus": None,
                    "minLotSize": 3,
                    "stagFaceValue": "10000.0000",
                    "trancheId": "4926e176-b0d2-4023-87b5-44ddf046f6ae",
                    "price": 99.6147,
                    "bondOfferType": "ACTIVE_OFFER",
                    "colorPriority": "primary",
                    "soldPercentage": 90.84,
                }
            ],
            "totalCount": 1,
            "filteredCount": 1,
        },
    }


@pytest.fixture
def search_tool_response() -> dict[str, Any]:
    """Normalized response shape for the search tool (top-level keys)."""
    return {
        "count": 2,
        "hasMore": True,
        "bonds": [
            {
                "gpiId": "GPID107037",
                "name": "MUTHOOT MCRED",
                "ytmc": 11.05,
                "coupon": 9.65,
                "tenureDays": 799,
                "pipFreq": 12,
                "assetClass": "NCD",
                "issuerLogoPath": "https://example.com/logo.png",
                "maturityDate": "25-Aug-2028",
                "callDate": None,
                "isin": "INE101Q07BZ6",
                "seniorCitizen": None,
                "tenureMonth": 27,
                "issuerId": "GPID103446",
                "callOrPutOption": "CALL",
                "sortedCreditRating": [{"ICRA": "A"}],
                "resultType": "instrument",
                "url": "https://goldenpi.com/bonds/INE101Q07BZ6/muthoot-mcred",
            },
            {
                "gpiId": "GPID107284",
                "name": "MUTHOOT FINCORP LIMITED",
                "ytmc": 10.5,
                "coupon": 10.4,
                "tenureDays": 2752,
                "pipFreq": 12,
                "assetClass": "NCD",
                "issuerLogoPath": "https://example.com/logo.png",
                "maturityDate": "30-Dec-2033",
                "callDate": None,
                "isin": "INE549K08590",
                "seniorCitizen": None,
                "tenureMonth": 92,
                "issuerId": "GPID100936",
                "callOrPutOption": "CALL",
                "sortedCreditRating": [{"CRISIL": "AA-"}],
                "resultType": "instrument",
                "url": "https://goldenpi.com/bonds/INE549K08590/muthoot-fincorp-limited",
            },
        ],
    }


def test_list_response_normalization_and_schema(list_api_response: dict[str, Any]):
    normalized = normalize_list_response(list_api_response, limit=10)

    assert normalized["totalCount"] == 1
    assert normalized["filteredCount"] == 1
    assert normalized["hasMore"] is False
    assert len(normalized["bonds"]) == 1

    parsed = ListBondsResponse.model_validate(normalized)
    assert parsed.totalCount == 1
    assert len(parsed.bonds) == 1
    assert parsed.bonds[0].gpiId == "GPID107017"
    assert parsed.bonds[0].tenureSlabs is not None
    assert len(parsed.bonds[0].tenureSlabs) == 1
    assert (
        parsed.bonds[0].url
        == "https://goldenpi.com/bonds/INE08XP07480/akara-capital"
    )


def test_search_response_top_level_schema(search_tool_response: dict[str, Any]):
    """The search tool response (top-level shape) validates against its schema."""
    parsed = SearchBondsResponse.model_validate(search_tool_response)
    assert parsed.count == 2
    assert parsed.hasMore is True
    assert len(parsed.bonds) == 2
    assert parsed.bonds[0].gpiId == "GPID107037"
    assert parsed.bonds[0].sortedCreditRating[0].model_extra == {"ICRA": "A"}
    assert (
        parsed.bonds[0].url
        == "https://goldenpi.com/bonds/INE101Q07BZ6/muthoot-mcred"
    )
    assert (
        parsed.bonds[1].url
        == "https://goldenpi.com/bonds/INE549K08590/muthoot-fincorp-limited"
    )


def test_search_normalization_handles_data_list():
    raw = {"meta": {"status": "success"}, "data": [{"gpiId": "GPID1", "name": "Test"}]}
    normalized = normalize_search_response(raw, limit=10)

    assert normalized == {
        "count": 1,
        "hasMore": False,
        "bonds": [{"gpiId": "GPID1", "name": "Test", "url": None}],
    }
    SearchBondsResponse.model_validate(normalized)


def test_search_normalization_handles_data_object():
    raw = {
        "meta": {"status": "success"},
        "data": {"count": 5, "hasMore": True, "bonds": [{"gpiId": "GPID1", "name": "Test"}]},
    }
    normalized = normalize_search_response(raw, limit=10)

    assert normalized["count"] == 5
    assert normalized["hasMore"] is True
    assert len(normalized["bonds"]) == 1
    SearchBondsResponse.model_validate(normalized)


def test_search_normalization_handles_top_level_results():
    raw = {"count": 3, "hasMore": False, "bonds": [{"gpiId": "GPID1", "name": "Test"}]}
    normalized = normalize_search_response(raw, limit=10)

    assert normalized["count"] == 3
    assert normalized["hasMore"] is False
    SearchBondsResponse.model_validate(normalized)


def test_bond_schema_preserves_unknown_fields():
    """Extra fields from the API are kept because models use extra='allow'."""
    bond = Bond.model_validate({"gpiId": "GPID1", "futureField": "kept"})
    assert bond.gpiId == "GPID1"
    assert bond.model_extra == {"futureField": "kept"}


def test_credit_rating_entry_allows_any_agency():
    entry = CreditRatingEntry.model_validate({"ICRA": "A", "CRISIL": "AA-"})
    assert entry.model_extra == {"ICRA": "A", "CRISIL": "AA-"}


def test_tenure_slab_parses_all_fields():
    slab = TenureSlab.model_validate(
        {
            "ytc": None,
            "ytm": 13.5,
            "ytmc": 13.5,
            "price": 99.99,
            "minUnits": 3,
            "minLotSize": 30000,
            "tenureDate": "7-Jan-2027",
            "tenureDays": 200,
            "currentYield": 12.8,
            "earlyExitYield": 13.6,
            "settlementDate": "22-Jun-2026",
            "accruedInterest": 157.8,
            "principalAmount": 29998.0,
            "settlementAmount": 30156.0,
            "perUnitPrincipalAmount": 9999.0,
        }
    )
    assert slab.ytm == 13.5
    assert slab.minUnits == 3


@pytest.mark.asyncio
async def test_list_bonds_tool_output_schema():
    tools = await mcp.list_tools()
    list_tool = next(t for t in tools if t.name == "goldenpi_list_bonds")
    schema = list_tool.output_schema

    assert schema is not None
    props = schema["properties"]
    assert set(props) == {"totalCount", "filteredCount", "hasMore", "bonds"}
    assert props["totalCount"]["description"]
    assert props["filteredCount"]["description"]
    assert props["hasMore"]["description"]
    assert props["bonds"]["description"]
    assert props["bonds"]["type"] == "array"


@pytest.mark.asyncio
async def test_search_bonds_tool_output_schema():
    tools = await mcp.list_tools()
    search_tool = next(t for t in tools if t.name == "goldenpi_search_bonds")
    schema = search_tool.output_schema

    assert schema is not None
    props = schema["properties"]
    assert set(props) == {"count", "hasMore", "bonds"}
    assert props["count"]["description"]
    assert props["hasMore"]["description"]
    assert props["bonds"]["description"]
