import pytest

from goldenpi_mcp.filters import build_filters


def test_default_baseline():
    filters = build_filters({})
    assert filters["assetClass"] == ["NCD", "NCD-IPO"]
    assert filters["listed"] == [1]


def test_credit_ratings():
    filters = build_filters({"credit_ratings": ["aaa", "a", "sovereign"]})
    assert sorted(filters["ratingIndex"]) == [-1, 1, 3, 4]
    # sovereign also forces listed=[0,1]
    assert filters["listed"] == [0, 1]


def test_yield_range():
    filters = build_filters({"min_yield": 8, "max_yield": 11})
    assert filters["ytmc"] == [8, 11]


def test_investment_amount():
    filters = build_filters({"min_investment_inr": 50000, "max_investment_inr": 200000})
    assert filters["settlementAmount"] == [50000, 200000]


def test_payment_frequencies():
    filters = build_filters({"payment_frequencies": ["annual", "monthly", "on-maturity"]})
    assert sorted(filters["pipFreq"]) == [0, 1, 12]


def test_issuer_types_gsec_sdl():
    filters = build_filters({"issuer_types": ["gsec", "sdl"]})
    assert "GOI" in filters["industryCateg"]
    assert "State Government" in filters["industryCateg"]
    assert "GSEC" in filters["assetClass"]
    assert "SDL" in filters["assetClass"]
    # sovereign-flavored filters default to listed=[0,1]
    assert filters["listed"] == [0, 1]


def test_tenure_preset():
    filters = build_filters({"tenure_preset": "1-5y"})
    assert filters["tenureMonth"] == [12, 59]


def test_investment_purpose_tax_free():
    filters = build_filters({"investment_purpose": "tax-free-investment"})
    assert filters["taxable"] == [0]


def test_investment_purpose_highest_safety_default():
    filters = build_filters({"investment_purpose": "highest-safety"})
    assert filters["ratingIndex"] == [1]


def test_investment_purpose_highest_safety_with_gsec():
    filters = build_filters(
        {"investment_purpose": "highest-safety", "asset_classes": ["GSEC", "SDL"]}
    )
    assert filters["ratingIndex"] == [-1]


def test_boolean_flags():
    filters = build_filters(
        {
            "nri_eligible_only": True,
            "secured_only": True,
            "perpetual_only": True,
            "call_option_only": True,
        }
    )
    assert filters["nriEligible"] == [1]
    assert filters["secured"] == [1]
    assert filters["perpetualBond"] == [1]
    assert filters["callOption"] == [1]


def test_advanced_filters():
    filters = build_filters(
        {
            "issuer_mode": "public",
            "bond_price_level": "discount",
            "bank_bond_tier": "tier_i",
            "seniority": "senior",
            "depository_listing": "both",
            "face_values": ["1000", "above-10-lacs"],
        }
    )
    assert filters["offerType"] == ["Public Placement"]
    assert filters["bondPriceLevel"] == [-1]
    assert filters["bTierCategory"] == ["I", "I & II"]
    assert filters["debtType"] == ["SENIOR"]
    assert filters["dpListed"] == ["BOTH"]
    assert filters["faceValue"] == [1000, -1]


def test_listed_override():
    filters = build_filters({"listed": [0]})
    assert filters["listed"] == [0]


def test_conflicting_tax_flags_raises():
    with pytest.raises(ValueError):
        build_filters({"tax_free_only": True, "taxable_only": True})
