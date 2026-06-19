"""goldenpi_get_bond_details tool implementation."""

from __future__ import annotations

from typing import Annotated, Any, Literal

from pydantic import Field

from ..client import GoldenPiError
from ..constants import api as API
from ..schemas import (
    Bond,
    BondDetailsResponse,
    CashFlow,
    CashFlowScheduleItem,
    Issuer,
    PurchaseDetail,
    ResearchData,
    SimilarBond,
)
from ..urls import build_bond_url
from ._shared import api_client, handle_goldenpi_error
from . import mcp


def _overview_payload(identifier: str) -> dict[str, Any]:
    return {
        API.GPI_ID: identifier,
        API.INCLUDE_OFFER_DETAIL: True,
        API.INCLUDE_EXTRA_PARAMS: API.BOND_OVERVIEW_EXTRA_PARAMS,
    }


def _cash_flow_payload(identifier: str, mode: Literal["current", "till_maturity"]) -> dict[str, Any]:
    payload: dict[str, Any] = {API.GPI_ID: identifier}
    if mode == "till_maturity":
        payload[API.TILL_MATURITY] = True
    return payload


def _similar_bonds_payload(isin: str, limit: int) -> dict[str, Any]:
    return {
        API.ISINS: [isin],
        API.MIN_NUM_OF_SIMILAR_BONDS: limit,
        API.EXTRA_PARAMS: API.SIMILAR_BONDS_EXTRA_PARAMS,
    }


def _same_issuer_payload(issuer_id: str, limit: int) -> dict[str, Any]:
    return {
        API.BONDS_LIST_FILTERS: {
            API.FILTERS: {
                "listed": [1],
                API.ISSUER_ID: [issuer_id],
                "assetClass": ["NCD"],
            },
            API.LIMIT: limit,
            API.INCLUDE_EXTRA_PARAMS: API.SAME_ISSUER_EXTRA_PARAMS,
        },
        API.INCLUDE_OFFER_DETAIL: True,
    }


def _build_purchase_detail(data: dict[str, Any]) -> PurchaseDetail | None:
    """Extract purchase/pricing fields from a raw API data object."""
    if not data:
        return None
    fields = {
        "isin",
        "cleanPrice",
        "ytmc",
        "ytm",
        "ytc",
        "ytp",
        "annualYield",
        "markup",
        "minLotSize",
        "lotMultiple",
        "settlementDate",
        "accruedInterest",
        "principalAmount",
        "settlementAmount",
        "averageInterest",
        "totalReturns",
        "totalInterest",
        "price",
        "callDate",
        "maturityDate",
    }
    subset = {k: data[k] for k in fields if k in data}
    if not subset:
        return None
    return PurchaseDetail.model_validate(subset)


def _build_cashflow(data: dict[str, Any]) -> CashFlow | None:
    """Build a CashFlow model from the raw /v0/bonds/cash-flow data object."""
    if not data:
        return None
    ip_schedule_raw = data.get("ipSchedule", [])
    ip_schedule = [CashFlowScheduleItem.model_validate(item) for item in ip_schedule_raw]
    is_staggered = data.get("isStaggeredMaturityBond", False)
    if not is_staggered and ip_schedule:
        is_staggered = any(
            (item.redemptionPercentage or 100) < 100 for item in ip_schedule
        )
    return CashFlow(
        ipSchedule=ip_schedule,
        isStaggeredMaturityBond=is_staggered,
        pdfString=data.get("pdfString"),
        name=data.get("name"),
    )


def _flatten_similar_bonds(data: dict[str, Any] | None) -> list[SimilarBond]:
    """Flatten the assetClass-keyed response from secondary similar bonds."""
    if not data:
        return []
    result: list[SimilarBond] = []
    for value in data.values():
        if isinstance(value, list):
            for item in value:
                item["url"] = build_bond_url(item)
                result.append(SimilarBond.model_validate(item))
    return result


def _build_issuer(
    overview_data: dict[str, Any],
    issuer_details_data: dict[str, Any] | None,
) -> Issuer:
    """Merge overview issuer fields with /issuer/details profile fields."""
    # Start with issuer-ish fields that already exist in the overview response.
    issuer: dict[str, Any] = {
        k: overview_data[k]
        for k in (
            "issuerName",
            "issuerLogoPath",
            "issuerAddress",
            "issuerHeadOffice",
            "issuerCurrentCEO",
            "issuerAnualRevenue",
            "issuerType",
            "issuerCompanyOverview",
            "issuerYearOfInception",
            "issuerAnalysis",
            "issuerNews",
            "issuerSlug",
            "industryCateg",
            "registrar",
            "trustee",
            "registrarAddress",
            "trusteeAddress",
            "executiveSummary",
        )
        if k in overview_data
    }

    # Overlay the richer issuer/details response without clobbering non-None values
    # with None from the details endpoint.
    if issuer_details_data:
        for key, value in issuer_details_data.items():
            if value is not None or key not in issuer:
                issuer[key] = value

    # Normalized aliases used by the Issuer schema.
    issuer["id"] = overview_data.get(API.ISSUER_ID) or issuer_details_data.get(API.ISSUER_ID) if issuer_details_data else overview_data.get(API.ISSUER_ID)
    issuer["name"] = overview_data.get("issuerName") or (
        issuer_details_data.get("issuerName") if issuer_details_data else None
    )
    issuer["logoUrl"] = overview_data.get("issuerLogoPath") or (
        issuer_details_data.get("issuerLogoPath") if issuer_details_data else None
    )
    issuer["headOffice"] = issuer.get("issuerHeadOffice")
    issuer["currentMdCeo"] = issuer.get("issuerCurrentCEO")
    issuer["annualRevenue"] = issuer.get("issuerAnualRevenue")
    issuer["companyOverview"] = issuer.get("issuerCompanyOverview")
    issuer["yearOfInception"] = issuer.get("issuerYearOfInception")

    return Issuer.model_validate(issuer)


@mcp.tool()
@handle_goldenpi_error
async def goldenpi_get_bond_details(
    identifier: Annotated[
        str,
        Field(min_length=1, description="ISIN or GoldenPi bond ID (gpiId)."),
    ],
    include_issuer: Annotated[
        bool,
        Field(default=True, description="Fetch and merge issuer profile details."),
    ] = True,
    include_cashflow: Annotated[
        bool,
        Field(default=True, description="Fetch the cash-flow schedule."),
    ] = True,
    cashflow_mode: Annotated[
        Literal["current", "till_maturity"],
        Field(
            default="current",
            description="Cash-flow mode: current selected slab or till maturity.",
        ),
    ] = "current",
    include_similar_bonds: Annotated[
        bool,
        Field(default=True, description="Fetch similar bonds."),
    ] = True,
    include_bonds_by_same_issuer: Annotated[
        bool,
        Field(default=True, description="Fetch other bonds from the same issuer."),
    ] = True,
    include_research_data: Annotated[
        bool,
        Field(
            default=True,
            description="Fetch issuer research, financial, and repayment data.",
        ),
    ] = True,
    max_similar_bonds: Annotated[
        int,
        Field(ge=1, le=20, default=6, description="Maximum similar bonds to fetch."),
    ] = 6,
    max_same_issuer_bonds: Annotated[
        int,
        Field(
            ge=1, le=20, default=6, description="Maximum same-issuer bonds to fetch."
        ),
    ] = 6,
) -> BondDetailsResponse:
    """Fetch comprehensive details for a single bond by ISIN or GPI ID.

    Calls POST /v0/bonds/overview and, depending on the flags, the issuer
    details, cash-flow, similar-bonds, same-issuer list, and issuer research
    endpoints. The results are merged into a single response object.
    """
    async with api_client() as client:
        overview_response = await client.post(
            API.BONDS_OVERVIEW_PATH, _overview_payload(identifier)
        )
        overview_data = overview_response.get(API.DATA, {}) or {}
        overview_data["url"] = build_bond_url(overview_data)
        instrument = Bond.model_validate(overview_data)

        # Optional calls should not fail the whole tool if one is unavailable.
        issuer: Issuer | None = None
        if include_issuer:
            try:
                issuer_response = await client.post(
                    API.BONDS_ISSUER_DETAILS_PATH, {API.GPI_ID: identifier}
                )
                issuer = _build_issuer(
                    overview_data, issuer_response.get(API.DATA, {})
                )
            except GoldenPiError:
                pass

        cashflow_data: dict[str, Any] | None = None
        if include_cashflow:
            try:
                cashflow_response = await client.post(
                    API.BONDS_CASH_FLOW_PATH,
                    _cash_flow_payload(identifier, cashflow_mode),
                )
                cashflow_data = cashflow_response.get(API.DATA, {})
            except GoldenPiError:
                pass

        similar_bonds: list[SimilarBond] | None = None
        if include_similar_bonds:
            try:
                isin = overview_data.get(API.ISIN)
                if isin:
                    similar_response = await client.post(
                        API.BONDS_SIMILAR_SECONDARY_PATH,
                        _similar_bonds_payload(isin, max_similar_bonds),
                    )
                    similar_bonds = _flatten_similar_bonds(
                        similar_response.get(API.DATA, {})
                    )
            except GoldenPiError:
                pass

        bonds_by_same_issuer: list[Bond] | None = None
        if include_bonds_by_same_issuer:
            try:
                issuer_id = overview_data.get(API.ISSUER_ID) or (
                    issuer.id if issuer else None
                )
                if issuer_id:
                    list_response = await client.post(
                        API.BONDS_LIST_PATH,
                        _same_issuer_payload(issuer_id, max_same_issuer_bonds),
                    )
                    bonds_by_same_issuer = []
                    for item in list_response.get(API.DATA, {}).get(
                        API.INST_LIST, []
                    ):
                        item["url"] = build_bond_url(item)
                        bonds_by_same_issuer.append(Bond.model_validate(item))
            except GoldenPiError:
                pass

        research_data: ResearchData | None = None
        if include_research_data:
            try:
                isin = overview_data.get(API.ISIN)
                if isin:
                    research_response = await client.post(
                        API.BONDS_INSTRUMENTS_RESEARCH_DATA_PATH,
                        {API.ISIN: isin},
                    )
                    research_data = ResearchData.model_validate(
                        research_response.get(API.DATA, {})
                    )
            except GoldenPiError:
                pass

        # Use cash-flow purchase details when available (more specific to the
        # selected slab/mode), otherwise fall back to overview purchase details.
        purchase_detail_source = cashflow_data if cashflow_data is not None else overview_data
        purchase_detail = _build_purchase_detail(purchase_detail_source)
        cashflow = _build_cashflow(cashflow_data) if cashflow_data is not None else None

    return BondDetailsResponse(
        instrument=instrument,
        issuer=issuer,
        purchaseDetail=purchase_detail,
        cashflow=cashflow,
        similarBonds=similar_bonds,
        bondsBySameIssuer=bonds_by_same_issuer,
        researchData=research_data,
    )
