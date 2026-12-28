"""Deterministic tests for the MarketPulse financial metrics."""

import pytest

from analytics.metrics import align_series, normalize_base100, period_return, relative_performance


def test_align_three_series_on_common_trading_days():
    # Only January 5 and 8 are present in all three series.
    series = {
        "CAC40": [
            {"date": "2026-01-08", "close": 8100},
            {"date": "2026-01-05", "close": 8000},
            {"date": "2026-01-06", "close": 8050},
            {"date": "2026-01-07", "close": 8080},
        ],
        "BNP": [
            {"date": "2026-01-05", "close": 80},
            {"date": "2026-01-07", "close": 82},
            {"date": "2026-01-08", "close": 84},
        ],
        "SG": [
            {"date": "2026-01-08", "close": 38},
            {"date": "2026-01-06", "close": 39},
            {"date": "2026-01-05", "close": 40},
        ],
    }

    aligned = align_series(series)

    assert aligned.keys() == series.keys()
    for rows in aligned.values():
        assert [row["date"] for row in rows] == ["2026-01-05", "2026-01-08"]

    assert [row["close"] for row in aligned["CAC40"]] == [8000, 8100]
    assert [row["close"] for row in aligned["BNP"]] == [80, 84]
    assert [row["close"] for row in aligned["SG"]] == [40, 38]


def test_base100_and_return_after_a_drop_and_recovery():
    rows = [{"close": 80}, {"close": 60}, {"close": 84}]

    base100 = normalize_base100(rows)

    assert base100[0] == 100.0
    assert base100 == pytest.approx([100.0, 75.0, 105.0])
    # A 25% drop followed by a 40% gain gives a cumulative return of 5%.
    assert period_return(rows) == pytest.approx(5.0)


def test_relative_performance_uses_only_the_shared_period():
    asset = [
        {"date": "2026-01-05", "close": 70},
        {"date": "2026-01-06", "close": 80},
        {"date": "2026-01-07", "close": 76},
    ]
    benchmark = [
        {"date": "2026-01-06", "close": 8000},
        {"date": "2026-01-07", "close": 7200},
        {"date": "2026-01-08", "close": 8100},
    ]

    # On January 6-7 the asset lost 5% and the benchmark lost 10%.
    assert relative_performance(asset, benchmark) == pytest.approx(5.0)


def test_align_series_rejects_duplicate_dates():
    rows = [
        {"date": "2026-01-05", "close": 80},
        {"date": "2026-01-05", "close": 81},
    ]

    with pytest.raises(ValueError, match="Duplicate date"):
        align_series({"BNP": rows})


@pytest.mark.parametrize(
    ("series", "error"),
    [
        ({" ": [{"date": "2026-01-05", "close": 80}]}, ValueError),
        ({"BNP": []}, ValueError),
        ({"BNP": [None]}, TypeError),
        ({"BNP": [{"close": 80}]}, ValueError),
        ({"BNP": [{"date": 20260105, "close": 80}]}, ValueError),
        ({"BNP": [{"date": "2026-02-30", "close": 80}]}, ValueError),
        ({"BNP": [{"date": "2026-01-05", "close": 0}]}, ValueError),
    ],
)
def test_align_series_rejects_invalid_input(series, error):
    with pytest.raises(error):
        align_series(series)


@pytest.mark.parametrize("metric", [period_return, normalize_base100])
@pytest.mark.parametrize(
    ("bad_row", "error"),
    [
        (None, TypeError),
        ({}, ValueError),
        ({"close": True}, ValueError),
        ({"close": -1}, ValueError),
        ({"close": "80"}, ValueError),
        ({"close": float("inf")}, ValueError),
    ],
)
def test_metrics_validate_intermediate_rows(metric, bad_row, error):
    rows = [{"close": 80}, bad_row, {"close": 84}]

    with pytest.raises(error):
        metric(rows)
