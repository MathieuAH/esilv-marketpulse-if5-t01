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


def test_normalize_provider_values_and_canonical_ticker():
    row = {
        "ticker": "BNP.PA",
        "date": "2024-02-29",
        "open": "80.25",
        "high": "82",
        "low": "79.5",
        "close": "81.75",
        "volume": "0",
    }

    result = normalize_records([row], "  BNP  ")

    assert result == [
        {
            "date": "2024-02-29",
            "ticker": "BNP",
            "open": 80.25,
            "high": 82.0,
            "low": 79.5,
            "close": 81.75,
            "volume": 0,
        }
    ]
    assert isinstance(result[0]["close"], float)
    assert isinstance(result[0]["volume"], int)


@pytest.mark.parametrize("ticker", ["   ", None])
def test_normalize_records_rejects_invalid_ticker(ticker):
    with pytest.raises(ValueError, match="Ticker"):
        normalize_records([valid_row()], ticker)


@pytest.mark.parametrize("rows", [{}, [None]])
def test_normalize_records_rejects_invalid_structure(rows):
    with pytest.raises(TypeError):
        normalize_records(rows, "BNP")


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("date", "2026-02-29"),
        ("date", 20260105),
        ("open", True),
        ("high", "not a number"),
        ("low", None),
        ("volume", 10.5),
        ("volume", False),
    ],
)
def test_normalize_records_rejects_invalid_field_in_second_row(field, value):
    second = valid_row()
    second["date"] = "2026-01-06"
    second[field] = value

    with pytest.raises(ValueError) as exc_info:
        normalize_records([valid_row(), second], "BNP")

    assert field in str(exc_info.value).lower()
