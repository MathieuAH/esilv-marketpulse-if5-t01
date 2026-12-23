import pytest

from data.schema import CANONICAL_KEYS, normalize_records


def valid_row():
    return {
        "date": "2026-01-05",
        "open": 100,
        "high": 110,
        "low": 95,
        "close": 105,
        "volume": 1000,
    }


def test_canonical_fields():
    result = normalize_records([valid_row()], "MSFT")

    assert tuple(result[0].keys()) == CANONICAL_KEYS


def test_invalid_nan():
    row = valid_row()
    row["open"] = float("nan")

    with pytest.raises(ValueError):
        normalize_records([row], "MSFT")


def test_invalid_infinity():
    row = valid_row()
    row["close"] = float("inf")

    with pytest.raises(ValueError):
        normalize_records([row], "MSFT")


def test_sort_by_date():
    row1 = valid_row()
    row2 = valid_row()

    row1["date"] = "2026-01-06"
    row2["date"] = "2026-01-05"

    result = normalize_records([row1, row2], "MSFT")

    assert result[0]["date"] == "2026-01-05"
    assert result[1]["date"] == "2026-01-06"


def test_missing_field():
    row = valid_row()
    del row["close"]

    with pytest.raises(ValueError):
        normalize_records([row], "MSFT")


def test_invalid_volume():
    row = valid_row()
    row["volume"] = -100

    with pytest.raises(ValueError):
        normalize_records([row], "MSFT")
