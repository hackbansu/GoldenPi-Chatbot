"""Tests for the goldenpi_get_bond_details tool."""

from __future__ import annotations

import httpx
import pytest
import respx

from goldenpi_mcp.constants.config import DEFAULT_BASE_URL
from goldenpi_mcp.tools.bond_details import goldenpi_get_bond_details


OVERVIEW_RESPONSE = {
    "meta": {"status": "success"},
    "data": {
        "name": "AKARA CAPITAL",
        "assetClass": "NCD",
        "sortedCrAndOutlook": [{"ICRA": "BBB/STABLE"}],
        "coupon": 12.8,
        "faceValue": 10000,
        "settlementAmount": 30042.2181,
        "perpetualBond": 0,
        "issuerLogoPath": "https://example.com/logo.png",
        "ytmc": 14,
        "pipFreq": 12,
        "customTags": "Regular Income, NBFC Corporate Bond",
        "callDate": None,
        "maturityDate": "7-May-2028",
        "tenureDays": 689,
        "taxable": 1,
        "bTier": None,
        "baselNorm": None,
        "isin": "INE08XP07480",
        "executiveSummary": "<ul><li>Summary</li></ul>",
        "couponType": "FIXED",
        "securityName": "12.8% Akara Capital Advisors Private Limited Secured Rated Listed NCD Maturity 7-May-2028",
        "fdInterestRate": {"Axis Bank": 6.75},
        "debtQuality": "<ul><li>SECURED</li></ul>",
        "termSheet": "https://example.com/im.pdf",
        "principalAmount": 29884.41,
        "accruedInterest": 157.8081,
        "nriEligible": 0,
        "loanEligible": 0,
        "note": None,
        "series": "B",
        "stepUpStepDown": None,
        "issueDate": "7-May-2026",
        "offerType": "Private Placement",
        "secured": 1,
        "listed": 1,
        "debtType": "SENIOR",
        "instrumentType": "Taxable",
        "ipoCloseDate": None,
        "ipoOpenDate": None,
        "ipoEarlyClosureDate": None,
        "gpiId": "GPID107017",
        "issuerName": "Akara Capital Advisors Private Limited",
        "scripId": None,
        "prospectusPath": "https://example.com/im.pdf",
        "allotmentDate": "7-May-2026",
        "listingDate": None,
        "registrar": "Bigshare Services Pvt. Limited",
        "trustee": "Beacon Trusteeship Limited",
        "trusteeAddress": "Mumbai",
        "registrarAddress": "Mumbai",
        "issuerAddress": None,
        "ratingRationalDocPath": {"ICRA": "https://example.com/rating.pdf"},
        "currentYield": 12.8495,
        "issuerMarketingTitle": None,
        "lockinMonths": None,
        "ytm": 14,
        "ytc": None,
        "dpListed": "BOTH",
        "callOrPutOption": "CALL",
        "afterMarketOrder": 1,
        "isinMarketingTitle": None,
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
        "maxYield": 14,
        "lastIpDate": "07-Jun-2026",
        "nextIpDate": "07-Jul-2026",
        "trancheId": "4926e176-b0d2-4023-87b5-44ddf046f6ae",
        "bondOfferType": "ACTIVE_OFFER",
        "price": 99.6147,
        "ratingDates": {"ICRA": "27-Feb-2026"},
        "issuedFaceValue": 10000,
        "soldPercentage": 90.88,
        "minLotSize": 3,
        "lotMultiple": 1,
    },
}


ISSUER_RESPONSE = {
    "meta": {"status": "success"},
    "data": {
        "industryCateg": "NBFC Corporate",
        "issuerLogoPath": "https://example.com/logo.png",
        "issuerType": "Corporate",
        "issuerId": "GPID102720",
        "issuerName": "Akara Capital Advisors Private Limited",
        "issuerNews": "<p>--</p>",
        "issuerHeadOffice": "New Delhi",
        "issuerCurrentCEO": "Mr. Tushar Aggarwal",
        "issuerAnualRevenue": "Rs 709.70 Cr (FY- 2025)",
        "issuerCompanyOverview": "<p>Overview</p>",
        "issuerYearOfInception": "2016",
        "issuerAnalysis": {},
        "issuerSlug": None,
    },
}


CASHFLOW_RESPONSE = {
    "meta": {"status": "success"},
    "data": {
        "ipSchedule": [
            {
                "date": "07-Jul-2026",
                "ipPayment": 10666.67,
                "earlyExit": False,
                "redemptionPercentage": 100,
                "redemptionValue": 1000000,
                "shutPeriod": False,
                "postTaxIp": 0,
            }
        ],
        "settlementAmount": 30042.2181,
        "principalAmount": 29884.41,
        "ytmc": 14,
        "accruedInterest": 157.8081,
        "minLotSize": 3,
    },
}


SIMILAR_BONDS_RESPONSE = {
    "meta": {"status": "success"},
    "data": {
        "NCD": [
            {
                "isin": "INE9999999999",
                "gpiId": "GPID999999",
                "name": "Similar Akara Bond",
                "assetClass": "NCD",
                "ytmc": 13.5,
                "issuerLogoPath": "https://example.com/similar-logo.png",
                "settlementAmount": 25000,
                "pipFreq": 12,
                "sortedCreditRating": [{"ICRA": "A"}],
                "stagFaceValue": "10000",
                "price": 99.5,
                "tenureDays": 500,
            }
        ]
    },
}


SAME_ISSUER_RESPONSE = {
    "meta": {"status": "success"},
    "data": {
        "instList": [
            {
                "gpiId": "GPID888888",
                "isin": "INE8888888888",
                "name": "Other Akara Bond",
                "assetClass": "NCD",
                "ytmc": 12.5,
                "issuerId": "GPID102720",
                "issuerLogoPath": "https://example.com/logo.png",
                "pipFreq": 12,
            }
        ],
        "totalCount": 1,
        "filteredCount": 1,
    },
}


RESEARCH_DATA_RESPONSE = {
    "meta": {"status": "success"},
    "data": {
        "repaymentDetails": {
            "amount": 311586349.51,
            "noOfInvestors": 6358,
            "repaymentsOnTime": 100,
            "defaultPercentage": 0,
            "totalInvestmentAmount": 1621428191.01,
            "showInvestmentAmount": False,
        },
        "companyFinancialDetails": [
            {"name": "Revenue", "charts": {"2023": 34912700000, "2024": 40157700000}}
        ],
        "companyFinancialLastUpdatedAt": "7-Apr-2026",
        "subscriptionDetails": [],
        "subscriptionDetailsLastUpdatedAt": "7-Apr-2026",
        "totalSubscriptionRatio": 0,
        "ratioAnalysisDetails": [
            {
                "title": "Net NPA",
                "benchmark": "Lower than 3%",
                "assessment": "Good",
                "description": "Net NPA ratio.",
                "charts": {"2023": 0.59, "2024": 0.65},
            }
        ],
        "keyFactors": {
            "keyFactors": ["Strong promoter group."],
            "strengths": ["Secured lending."],
            "weakness": ["Concentration risk."],
        },
        "parentCompanyName": None,
    },
}


@pytest.fixture(autouse=True)
def static_token_env(monkeypatch):
    monkeypatch.setenv("GOLDENPI_CLIENT_TOKEN", "static-token")


@respx.mock
async def test_get_bond_details_full_response():
    overview_route = respx.post(f"{DEFAULT_BASE_URL}/v0/bonds/overview").mock(
        return_value=httpx.Response(200, json=OVERVIEW_RESPONSE)
    )
    issuer_route = respx.post(f"{DEFAULT_BASE_URL}/v0/bonds/issuer/details").mock(
        return_value=httpx.Response(200, json=ISSUER_RESPONSE)
    )
    cashflow_route = respx.post(f"{DEFAULT_BASE_URL}/v0/bonds/cash-flow").mock(
        return_value=httpx.Response(200, json=CASHFLOW_RESPONSE)
    )
    similar_route = respx.post(
        f"{DEFAULT_BASE_URL}/v0/bonds/similar-bonds/secondary-bonds"
    ).mock(return_value=httpx.Response(200, json=SIMILAR_BONDS_RESPONSE))
    same_issuer_route = respx.post(f"{DEFAULT_BASE_URL}/v0/bonds/list").mock(
        return_value=httpx.Response(200, json=SAME_ISSUER_RESPONSE)
    )

    result = await goldenpi_get_bond_details(
        "INE08XP07480", include_research_data=False
    )

    assert result.instrument.gpiId == "GPID107017"
    assert result.instrument.isin == "INE08XP07480"
    assert (
        result.instrument.url
        == "https://goldenpi.com/bonds/INE08XP07480/akara-capital"
    )
    assert result.issuer is not None
    assert result.issuer.name == "Akara Capital Advisors Private Limited"
    assert result.issuer.industryCateg == "NBFC Corporate"
    assert result.purchaseDetail is not None
    assert result.purchaseDetail.settlementAmount == 30042.2181
    assert result.cashflow is not None
    assert len(result.cashflow.ipSchedule) == 1
    assert result.similarBonds is not None
    assert len(result.similarBonds) == 1
    assert result.similarBonds[0].gpiId == "GPID999999"
    assert (
        result.similarBonds[0].url
        == "https://goldenpi.com/bonds/INE9999999999/similar-akara-bond"
    )
    assert result.bondsBySameIssuer is not None
    assert len(result.bondsBySameIssuer) == 1
    assert result.bondsBySameIssuer[0].gpiId == "GPID888888"
    assert (
        result.bondsBySameIssuer[0].url
        == "https://goldenpi.com/bonds/INE8888888888/other-akara-bond"
    )

    # Verify payloads
    overview_payload = overview_route.calls.last.request.content
    assert b'"gpiId"' in overview_payload
    assert b'"includeOfferDetail":true' in overview_payload
    issuer_payload = issuer_route.calls.last.request.content
    assert b'"gpiId"' in issuer_payload
    cashflow_payload = cashflow_route.calls.last.request.content
    assert b'"gpiId"' in cashflow_payload
    assert b'"tillMaturity"' not in cashflow_payload
    similar_payload = similar_route.calls.last.request.content
    assert b'"isins"' in similar_payload
    same_issuer_payload = same_issuer_route.calls.last.request.content
    assert b'"issuerId"' in same_issuer_payload


@respx.mock
async def test_get_bond_details_minimal():
    respx.post(f"{DEFAULT_BASE_URL}/v0/bonds/overview").mock(
        return_value=httpx.Response(200, json=OVERVIEW_RESPONSE)
    )

    result = await goldenpi_get_bond_details(
        "INE08XP07480",
        include_issuer=False,
        include_cashflow=False,
        include_similar_bonds=False,
        include_bonds_by_same_issuer=False,
        include_research_data=False,
    )

    assert result.instrument.gpiId == "GPID107017"
    assert result.issuer is None
    assert result.cashflow is None
    assert result.similarBonds is None
    assert result.bondsBySameIssuer is None


@respx.mock
async def test_get_bond_details_till_maturity_cashflow():
    respx.post(f"{DEFAULT_BASE_URL}/v0/bonds/overview").mock(
        return_value=httpx.Response(200, json=OVERVIEW_RESPONSE)
    )
    respx.post(f"{DEFAULT_BASE_URL}/v0/bonds/issuer/details").mock(
        return_value=httpx.Response(200, json=ISSUER_RESPONSE)
    )
    cashflow_route = respx.post(f"{DEFAULT_BASE_URL}/v0/bonds/cash-flow").mock(
        return_value=httpx.Response(200, json=CASHFLOW_RESPONSE)
    )
    respx.post(
        f"{DEFAULT_BASE_URL}/v0/bonds/similar-bonds/secondary-bonds"
    ).mock(return_value=httpx.Response(200, json=SIMILAR_BONDS_RESPONSE))
    respx.post(f"{DEFAULT_BASE_URL}/v0/bonds/list").mock(
        return_value=httpx.Response(200, json=SAME_ISSUER_RESPONSE)
    )

    await goldenpi_get_bond_details(
        "INE08XP07480",
        cashflow_mode="till_maturity",
        include_research_data=False,
    )

    cashflow_payload = cashflow_route.calls.last.request.content
    assert b'"tillMaturity":true' in cashflow_payload


@respx.mock
async def test_get_bond_details_optional_calls_fail_gracefully():
    respx.post(f"{DEFAULT_BASE_URL}/v0/bonds/overview").mock(
        return_value=httpx.Response(200, json=OVERVIEW_RESPONSE)
    )
    respx.post(f"{DEFAULT_BASE_URL}/v0/bonds/issuer/details").mock(
        return_value=httpx.Response(500, json={"error": "server error"})
    )
    respx.post(f"{DEFAULT_BASE_URL}/v0/bonds/cash-flow").mock(
        return_value=httpx.Response(500, json={"error": "server error"})
    )
    respx.post(
        f"{DEFAULT_BASE_URL}/v0/bonds/similar-bonds/secondary-bonds"
    ).mock(return_value=httpx.Response(500, json={"error": "server error"}))
    respx.post(f"{DEFAULT_BASE_URL}/v0/bonds/list").mock(
        return_value=httpx.Response(500, json={"error": "server error"})
    )

    result = await goldenpi_get_bond_details(
        "INE08XP07480", include_research_data=False
    )

    assert result.instrument.gpiId == "GPID107017"
    assert result.issuer is None
    assert result.cashflow is None
    assert result.similarBonds is None
    assert result.bondsBySameIssuer is None


@respx.mock
async def test_get_bond_details_overview_error_returns_error_response():
    respx.post(f"{DEFAULT_BASE_URL}/v0/bonds/overview").mock(
        return_value=httpx.Response(
            400,
            json={
                "title": "Bad Request",
                "status": 400,
                "description": "Invalid bond identifier",
            },
        )
    )

    result = await goldenpi_get_bond_details("INVALID")

    assert result.get("error") is True
    assert result.get("status") == 400


@respx.mock
async def test_get_bond_details_research_data():
    respx.post(f"{DEFAULT_BASE_URL}/v0/bonds/overview").mock(
        return_value=httpx.Response(200, json=OVERVIEW_RESPONSE)
    )
    research_route = respx.post(
        f"{DEFAULT_BASE_URL}/v0/bonds/instruments-research-data"
    ).mock(return_value=httpx.Response(200, json=RESEARCH_DATA_RESPONSE))

    result = await goldenpi_get_bond_details(
        "INE08XP07480",
        include_issuer=False,
        include_cashflow=False,
        include_similar_bonds=False,
        include_bonds_by_same_issuer=False,
    )

    assert result.researchData is not None
    assert result.researchData.repaymentDetails is not None
    assert result.researchData.repaymentDetails.noOfInvestors == 6358
    assert len(result.researchData.companyFinancialDetails) == 1
    assert result.researchData.companyFinancialDetails[0].name == "Revenue"
    assert len(result.researchData.ratioAnalysisDetails) == 1
    assert result.researchData.ratioAnalysisDetails[0].title == "Net NPA"
    assert result.researchData.keyFactors is not None
    assert result.researchData.keyFactors.strengths == ["Secured lending."]

    research_payload = research_route.calls.last.request.content
    assert b'"isin"' in research_payload
    assert b'"INE08XP07480"' in research_payload


@respx.mock
async def test_get_bond_details_research_data_disabled():
    respx.post(f"{DEFAULT_BASE_URL}/v0/bonds/overview").mock(
        return_value=httpx.Response(200, json=OVERVIEW_RESPONSE)
    )
    research_route = respx.post(
        f"{DEFAULT_BASE_URL}/v0/bonds/instruments-research-data"
    ).mock(return_value=httpx.Response(200, json=RESEARCH_DATA_RESPONSE))

    result = await goldenpi_get_bond_details(
        "INE08XP07480",
        include_issuer=False,
        include_cashflow=False,
        include_similar_bonds=False,
        include_bonds_by_same_issuer=False,
        include_research_data=False,
    )

    assert result.researchData is None
    assert not research_route.called
