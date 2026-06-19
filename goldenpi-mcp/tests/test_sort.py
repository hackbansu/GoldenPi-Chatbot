import pytest

from goldenpi_mcp.sort import DEFAULT_SORT, SORT_OPTIONS, get_sort_by, sort_choices


def test_default_sort():
    assert get_sort_by(None) == {"key": "ytmc", "type": "desc"}
    assert get_sort_by("") == {"key": "ytmc", "type": "desc"}
    assert get_sort_by(DEFAULT_SORT) == {"key": "ytmc", "type": "desc"}


def test_all_sort_options():
    for slug, expected in SORT_OPTIONS.items():
        assert get_sort_by(slug) == expected


def test_invalid_sort_raises():
    with pytest.raises(ValueError):
        get_sort_by("not-a-sort")


def test_sort_choices():
    assert set(sort_choices()) == set(SORT_OPTIONS.keys())
