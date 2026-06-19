"""goldenpi_list_bonds tool implementation."""

from __future__ import annotations

from typing import Annotated, Literal

from pydantic import Field

from ..constants import config as CFG
from ..constants.filters import PARAM_DESCRIPTIONS as DESC
from ..filters import build_filters
from ..normalize import normalize_list_response
from ..schemas import ListBondsResponse
from ..sort import get_sort_by
from ..types import (
    AssetClass,
    BankBondTier,
    BondPriceLevel,
    CreditRating,
    DepositoryListing,
    FaceValue,
    InvestmentPurpose,
    IssuerMode,
    IssuerType,
    PaymentFrequency,
    Seniority,
    SortByList,
    TenurePreset,
)
from ._shared import api_client, handle_goldenpi_error, limit_field, offset_field
from . import mcp


@mcp.tool()
@handle_goldenpi_error
async def goldenpi_list_bonds(
    sort_by: Annotated[
        SortByList,
        Field(default="yield-high-to-low", description=DESC["sort_by"]),
    ] = "yield-high-to-low",
    limit: limit_field() = CFG.DEFAULT_LIMIT,
    offset: offset_field() = CFG.DEFAULT_OFFSET,
    asset_classes: Annotated[
        list[AssetClass] | None,
        Field(default=None, description=DESC["asset_classes"]),
    ] = None,
    credit_ratings: Annotated[
        list[CreditRating] | None,
        Field(default=None, description=DESC["credit_ratings"]),
    ] = None,
    min_yield: Annotated[
        float | None,
        Field(default=None, description=DESC["min_yield"]),
    ] = None,
    max_yield: Annotated[
        float | None,
        Field(default=None, description=DESC["max_yield"]),
    ] = None,
    min_investment_inr: Annotated[
        float | None,
        Field(default=None, description=DESC["min_investment_inr"]),
    ] = None,
    max_investment_inr: Annotated[
        float | None,
        Field(default=None, description=DESC["max_investment_inr"]),
    ] = None,
    payment_frequencies: Annotated[
        list[PaymentFrequency] | None,
        Field(default=None, description=DESC["payment_frequencies"]),
    ] = None,
    issuer_types: Annotated[
        list[IssuerType] | None,
        Field(default=None, description=DESC["issuer_types"]),
    ] = None,
    min_tenure_months: Annotated[
        int | None,
        Field(ge=0, default=None, description=DESC["min_tenure_months"]),
    ] = None,
    max_tenure_months: Annotated[
        int | None,
        Field(ge=0, default=None, description=DESC["max_tenure_months"]),
    ] = None,
    tenure_preset: Annotated[
        TenurePreset | None,
        Field(default=None, description=DESC["tenure_preset"]),
    ] = None,
    investment_purpose: Annotated[
        InvestmentPurpose | None,
        Field(default=None, description=DESC["investment_purpose"]),
    ] = None,
    tax_free_only: Annotated[
        bool,
        Field(default=False, description=DESC["tax_free_only"]),
    ] = False,
    taxable_only: Annotated[
        bool,
        Field(default=False, description=DESC["taxable_only"]),
    ] = False,
    nri_eligible_only: Annotated[
        bool,
        Field(default=False, description=DESC["nri_eligible_only"]),
    ] = False,
    secured_only: Annotated[
        bool,
        Field(default=False, description=DESC["secured_only"]),
    ] = False,
    unsecured_only: Annotated[
        bool,
        Field(default=False, description=DESC["unsecured_only"]),
    ] = False,
    perpetual_only: Annotated[
        bool,
        Field(default=False, description=DESC["perpetual_only"]),
    ] = False,
    non_perpetual_only: Annotated[
        bool,
        Field(default=False, description=DESC["non_perpetual_only"]),
    ] = False,
    call_option_only: Annotated[
        bool,
        Field(default=False, description=DESC["call_option_only"]),
    ] = False,
    no_call_option_only: Annotated[
        bool,
        Field(default=False, description=DESC["no_call_option_only"]),
    ] = False,
    issuer_mode: Annotated[
        IssuerMode | None,
        Field(default=None, description=DESC["issuer_mode"]),
    ] = None,
    face_values: Annotated[
        list[FaceValue] | None,
        Field(default=None, description=DESC["face_values"]),
    ] = None,
    bond_price_level: Annotated[
        BondPriceLevel | None,
        Field(default=None, description=DESC["bond_price_level"]),
    ] = None,
    bank_bond_tier: Annotated[
        BankBondTier | None,
        Field(default=None, description=DESC["bank_bond_tier"]),
    ] = None,
    seniority: Annotated[
        Seniority | None,
        Field(default=None, description=DESC["seniority"]),
    ] = None,
    depository_listing: Annotated[
        DepositoryListing | None,
        Field(default=None, description=DESC["depository_listing"]),
    ] = None,
    pledge_for_fno_only: Annotated[
        bool,
        Field(default=False, description=DESC["pledge_for_fno_only"]),
    ] = False,
    huf_tax_exemption_only: Annotated[
        bool,
        Field(default=False, description=DESC["huf_tax_exemption_only"]),
    ] = False,
    spotlight_only: Annotated[
        bool,
        Field(default=False, description=DESC["spotlight_only"]),
    ] = False,
    listed: Annotated[
        list[Literal[0, 1]] | None,
        Field(default=None, description=DESC["listed"]),
    ] = None,
    include_marketing_details: Annotated[
        bool,
        Field(default=False, description=DESC["include_marketing_details"]),
    ] = False,
) -> ListBondsResponse:
    """Filtered, paginated bond discovery via POST /v0/bonds/list.

    This tool does **not** support free-text search. If you need to search by
    name, ISIN, or issuer, use ``goldenpi_search_bonds`` instead.
    """
    params = {
        "sort_by": sort_by,
        "limit": limit,
        "offset": offset,
        "asset_classes": asset_classes,
        "credit_ratings": credit_ratings,
        "min_yield": min_yield,
        "max_yield": max_yield,
        "min_investment_inr": min_investment_inr,
        "max_investment_inr": max_investment_inr,
        "payment_frequencies": payment_frequencies,
        "issuer_types": issuer_types,
        "min_tenure_months": min_tenure_months,
        "max_tenure_months": max_tenure_months,
        "tenure_preset": tenure_preset,
        "investment_purpose": investment_purpose,
        "tax_free_only": tax_free_only,
        "taxable_only": taxable_only,
        "nri_eligible_only": nri_eligible_only,
        "secured_only": secured_only,
        "unsecured_only": unsecured_only,
        "perpetual_only": perpetual_only,
        "non_perpetual_only": non_perpetual_only,
        "call_option_only": call_option_only,
        "no_call_option_only": no_call_option_only,
        "issuer_mode": issuer_mode,
        "face_values": face_values,
        "bond_price_level": bond_price_level,
        "bank_bond_tier": bank_bond_tier,
        "seniority": seniority,
        "depository_listing": depository_listing,
        "pledge_for_fno_only": pledge_for_fno_only,
        "huf_tax_exemption_only": huf_tax_exemption_only,
        "spotlight_only": spotlight_only,
        "listed": listed,
        "include_marketing_details": include_marketing_details,
    }

    filters = build_filters(params)
    sort_obj = get_sort_by(sort_by)

    async with api_client() as client:
        response = await client.list_bonds(
            filters=filters,
            sort_by=sort_obj,
            limit=limit,
            offset=offset,
            include_marketing_details=include_marketing_details,
        )
        return normalize_list_response(response, limit)
