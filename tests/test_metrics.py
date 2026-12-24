import pytest

from analytics.metrics import align_series, normalize_base100, period_return, relative_performance


def test_align_series_missing_dates():
    aapl = [
        {"date": "2026-01-07", "close": 110},
        {"date": "2026-01-05", "close": 100},
        {"date": "2026-01-06", "close": 105},
    ]

    msft = [
        {"date": "2026-01-05", "close": 200},
        {"date": "2026-01-07", "close": 210},
    ]

    result = align_series(
        {
            "AAPL": aapl,
            "MSFT": msft,
        }
    )

    assert [row["date"] for row in result["AAPL"]] == [
        "2026-01-05",
        "2026-01-07",
    ]

    assert [row["date"] for row in result["MSFT"]] == [
        "2026-01-05",
        "2026-01-07",
    ]


def test_align_series_empty():
    with pytest.raises(ValueError):
        align_series({})


def test_align_series_no_common_dates():
    series = {
        "AAPL": [{"date": "2026-01-05", "close": 100}],
        "MSFT": [{"date": "2026-01-06", "close": 200}],
    }

    with pytest.raises(ValueError):
        align_series(series)


def test_period_return_positive():
    rows = [
        {"close": 100},
        {"close": 105},
        {"close": 115},
    ]

    assert period_return(rows) == pytest.approx(15.0)


def test_period_return_negative():
    rows = [
        {"close": 100},
        {"close": 90},
    ]

    assert period_return(rows) == pytest.approx(-10.0)


def test_period_return_zero():
    rows = [
        {"close": 100},
        {"close": 100},
    ]

    assert period_return(rows) == pytest.approx(0.0)


def test_period_return_empty():
    with pytest.raises(ValueError):
        period_return([])


def test_period_return_invalid_price():
    rows = [
        {"close": 100},
        {"close": float("nan")},
    ]

    with pytest.raises(ValueError):
        period_return(rows)


def test_period_return_single_observation():
    with pytest.raises(ValueError):
        period_return([{"close": 100}])


def test_normalize_base100():
    rows = [
        {"close": 200},
        {"close": 210},
        {"close": 220},
    ]

    result = normalize_base100(rows)

    assert result == pytest.approx([100.0, 105.0, 110.0])


def test_normalize_base100_single_observation():
    rows = [{"close": 150}]

    assert normalize_base100(rows) == [100.0]


def test_normalize_base100_empty():
    with pytest.raises(ValueError):
        normalize_base100([])


def test_normalize_base100_zero_price():
    rows = [
        {"close": 100},
        {"close": 0},
    ]

    with pytest.raises(ValueError):
        normalize_base100(rows)


def test_normalize_base100_infinity():
    rows = [
        {"close": 100},
        {"close": float("inf")},
    ]

    with pytest.raises(ValueError):
        normalize_base100(rows)


def test_relative_performance_positive():
    asset = [
        {"date": "2026-01-05", "close": 100},
        {"date": "2026-01-06", "close": 115},
    ]

    benchmark = [
        {"date": "2026-01-05", "close": 200},
        {"date": "2026-01-06", "close": 216},
    ]

    result = relative_performance(asset, benchmark)

    assert result == pytest.approx(7.0)


def test_relative_performance_negative():
    asset = [
        {"date": "2026-01-05", "close": 100},
        {"date": "2026-01-06", "close": 105},
    ]

    benchmark = [
        {"date": "2026-01-05", "close": 200},
        {"date": "2026-01-06", "close": 220},
    ]

    result = relative_performance(asset, benchmark)

    assert result == pytest.approx(-5.0)


def test_relative_performance_missing_dates():
    asset = [
        {"date": "2026-01-05", "close": 100},
        {"date": "2026-01-06", "close": 105},
        {"date": "2026-01-07", "close": 110},
    ]

    benchmark = [
        {"date": "2026-01-05", "close": 200},
        {"date": "2026-01-07", "close": 210},
    ]

    result = relative_performance(asset, benchmark)

    assert result == pytest.approx(5.0)


def test_relative_performance_no_common_dates():
    asset = [
        {"date": "2026-01-05", "close": 100},
    ]

    benchmark = [
        {"date": "2026-01-06", "close": 200},
    ]

    with pytest.raises(ValueError):
        relative_performance(asset, benchmark)


def test_relative_performance_single_common_date():
    asset = [
        {"date": "2026-01-05", "close": 100},
        {"date": "2026-01-06", "close": 110},
    ]

    benchmark = [
        {"date": "2026-01-05", "close": 200},
        {"date": "2026-01-07", "close": 210},
    ]

    with pytest.raises(ValueError):
        relative_performance(asset, benchmark)
