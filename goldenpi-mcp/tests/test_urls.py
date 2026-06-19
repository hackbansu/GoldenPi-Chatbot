"""Tests for GoldenPi URL helpers."""

from __future__ import annotations

import pytest

from goldenpi_mcp.urls import build_bond_url, slugify


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("AKARA CAPITAL", "akara-capital"),
        ("Muthoot McreD", "muthoot-mcred"),
        ("12.8% Akara Capital", "12-8-akara-capital"),
        ("Bond's Name", "bonds-name"),
        ("--multiple---dashes--", "multiple-dashes"),
    ],
)
def test_slugify(raw: str, expected: str) -> None:
    assert slugify(raw) == expected


def test_build_bond_url_normal_ncd() -> None:
    bond = {
        "name": "AKARA CAPITAL",
        "assetClass": "NCD",
        "isin": "INE08XP07480",
        "gpiId": "GPID107017",
    }
    assert build_bond_url(bond) == "https://goldenpi.com/bonds/INE08XP07480/akara-capital"


def test_build_bond_url_ncd_ipo() -> None:
    bond = {
        "name": "SAMPLE IPO BOND",
        "assetClass": "NCD-IPO",
        "gpiId": "GPID123456",
    }
    assert build_bond_url(bond) == "https://goldenpi.com/bond-ipo/GPID123456/sample-ipo-bond"


def test_build_bond_url_missing_isin() -> None:
    bond = {"name": "No ISIN", "assetClass": "NCD"}
    assert build_bond_url(bond) is None


def test_build_bond_url_missing_gpi_id_for_ipo() -> None:
    bond = {"name": "No GPI ID", "assetClass": "NCD-IPO", "isin": "INE123456789"}
    assert build_bond_url(bond) is None
