"""Sanity tests for constants and type consistency."""

from typing import get_args

from goldenpi_mcp import constants as C
from goldenpi_mcp.constants import filters as F
from goldenpi_mcp.sort import SORT_OPTIONS
from goldenpi_mcp.types import (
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
    SortBySearch,
    TenurePreset,
)


def test_config_defaults_are_reasonable():
    assert C.DEFAULT_BASE_URL.startswith("https://")
    assert C.DEFAULT_PARTNER_ID
    assert C.DEFAULT_DEPOSITORY_ID
    assert C.DEFAULT_TIMEOUT > 0
    assert C.MIN_LIMIT == 1
    assert C.MAX_LIMIT == 50


def test_api_paths_start_with_v0():
    assert C.AUTH_HANDSHAKE_PATH.startswith("/v0/")
    assert C.BONDS_LIST_PATH.startswith("/v0/")
    assert C.BONDS_SEARCH_PATH.startswith("/v0/")


def test_auth_error_fragments_are_lowercase():
    for fragment in C.AUTH_ERROR_FRAGMENTS:
        assert fragment == fragment.lower()
        assert fragment


def test_asset_classes_have_mappings_or_defaults():
    slugs = set(get_args(AssetClass))
    assert F.DEFAULT_ASSET_CLASSES
    assert all(a in slugs for a in F.DEFAULT_ASSET_CLASSES)
    assert all(a in slugs for a in F.EXTENDED_ASSET_CLASSES)


def test_credit_rating_literal_matches_map():
    assert set(get_args(CreditRating)) == set(F.CREDIT_RATING_MAP)


def test_payment_frequency_literal_matches_map():
    assert set(get_args(PaymentFrequency)) == set(F.PAYMENT_FREQUENCY_MAP)


def test_issuer_type_literal_matches_map():
    assert set(get_args(IssuerType)) == set(F.ISSUER_TYPE_MAP)
    assert F.GOVERNMENT_ISSUER_TYPES.issubset(set(get_args(IssuerType)))


def test_tenure_preset_literal_matches_map():
    assert set(get_args(TenurePreset)) == set(F.TENURE_PRESET_MAP)


def test_face_value_literal_matches_map():
    assert set(get_args(FaceValue)) == set(F.FACE_VALUE_MAP)


def test_bond_price_level_literal_matches_map():
    assert set(get_args(BondPriceLevel)) == set(F.BOND_PRICE_LEVEL_MAP)


def test_bank_bond_tier_literal_matches_map():
    assert set(get_args(BankBondTier)) == set(F.BANK_BOND_TIER_MAP)


def test_seniority_literal_matches_map():
    assert set(get_args(Seniority)) == set(F.SENIORITY_MAP)


def test_depository_listing_literal_matches_map():
    assert set(get_args(DepositoryListing)) == set(F.DEPOSITORY_LISTING_MAP)


def test_issuer_mode_literal_matches_map():
    assert set(get_args(IssuerMode)) == set(F.ISSUER_MODE_MAP)


def test_investment_purpose_literals_have_handlers():
    known = set(F.INVESTMENT_PURPOSE_PRESETS) | {F.INVESTMENT_PURPOSE_HIGHEST_SAFETY}
    assert set(get_args(InvestmentPurpose)) == known


def test_sort_literals_match_sort_options():
    assert set(get_args(SortByList)).issubset(set(SORT_OPTIONS))
    assert set(get_args(SortBySearch)).issubset(set(SORT_OPTIONS))


def test_range_filter_keys_are_known():
    for key in F.RANGE_FILTER_KEYS:
        assert isinstance(key, str)
        assert key


def test_boolean_flags_use_known_keys():
    for _param_name, filter_key, value_when_true in F.BOOLEAN_FLAGS:
        assert isinstance(filter_key, str)
        assert isinstance(value_when_true, list)


def test_descriptions_cover_tool_parameters():
    expected = {
        "sort_by",
        "limit",
        "offset",
        "asset_classes",
        "credit_ratings",
        "min_yield",
        "max_yield",
        "min_investment_inr",
        "max_investment_inr",
        "payment_frequencies",
        "issuer_types",
        "min_tenure_months",
        "max_tenure_months",
        "tenure_preset",
        "investment_purpose",
        "tax_free_only",
        "taxable_only",
        "nri_eligible_only",
        "secured_only",
        "unsecured_only",
        "perpetual_only",
        "non_perpetual_only",
        "call_option_only",
        "no_call_option_only",
        "issuer_mode",
        "face_values",
        "bond_price_level",
        "bank_bond_tier",
        "seniority",
        "depository_listing",
        "pledge_for_fno_only",
        "huf_tax_exemption_only",
        "spotlight_only",
        "listed",
        "include_marketing_details",
        "search_filter",
    }
    assert expected.issubset(set(F.PARAM_DESCRIPTIONS))
    for desc in F.PARAM_DESCRIPTIONS.values():
        assert isinstance(desc, str)
        assert desc.strip()
