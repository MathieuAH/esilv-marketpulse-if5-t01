import importlib

import pytest

import main
from app.snapshot import build_comparison_snapshot


def _row(date_str: str, close: float) -> dict[str, object]:
    return {"date": date_str, "close": close}


def _valid_inputs() -> tuple[
    dict[str, str],
    list[dict[str, object]],
    list[dict[str, str]],
    list[list[dict[str, object]]],
]:
    benchmark_meta = {"ticker": "SP500", "name": "S&P 500"}
    benchmark_rows = [
        _row("2026-01-02", 100.0),
        _row("2026-01-03", 102.0),
        _row("2026-01-05", 104.0),
    ]
    instruments_meta = [
        {"ticker": "MSFT", "name": "Microsoft"},
        {"ticker": "NVDA", "name": "NVIDIA"},
    ]
    instruments_rows = [
        [
            _row("2026-01-02", 200.0),
            _row("2026-01-03", 210.0),
            _row("2026-01-05", 224.0),
        ],
        [
            _row("2026-01-02", 50.0),
            _row("2026-01-03", 49.0),
            _row("2026-01-05", 51.0),
        ],
    ]
    return benchmark_meta, benchmark_rows, instruments_meta, instruments_rows


def test_build_snapshot_valid_returns_relative_and_base100() -> None:
    b_meta, b_rows, i_meta, i_rows = _valid_inputs()

    snapshot = build_comparison_snapshot(
        provider_label="OFFLINE_FIXTURE",
        period_label="1y",
        interval_label="1d",
        benchmark_meta=b_meta,
        benchmark_rows=b_rows,
        instruments_meta=i_meta,
        instruments_rows=i_rows,
    )

    assert snapshot["provider"] == "OFFLINE_FIXTURE"
    assert snapshot["period"] == "1y"
    assert snapshot["interval"] == "1d"
    assert snapshot["dates_count"] == 3

    assert snapshot["benchmark"] == {
        "ticker": "SP500",
        "name": "S&P 500",
        "period_return_pct": pytest.approx(4.0),
    }

    inst_a, inst_b = snapshot["instruments"]
    assert inst_a["ticker"] == "MSFT"
    assert inst_a["period_return_pct"] == pytest.approx(12.0)
    assert inst_a["relative_performance_pts"] == pytest.approx(8.0)

    assert inst_b["ticker"] == "NVDA"
    assert inst_b["period_return_pct"] == pytest.approx(2.0)
    assert inst_b["relative_performance_pts"] == pytest.approx(-2.0)

    assert [p["value"] for p in snapshot["base_100"]["SP500"]] == pytest.approx(
        [100.0, 102.0, 104.0]
    )
    assert [p["value"] for p in snapshot["base_100"]["MSFT"]] == pytest.approx(
        [100.0, 105.0, 112.0]
    )
    assert [p["value"] for p in snapshot["base_100"]["NVDA"]] == pytest.approx([100.0, 98.0, 102.0])


def test_build_snapshot_aligns_missing_dates() -> None:
    b_meta, b_rows, i_meta, i_rows = _valid_inputs()
    # Remove 2026-01-03 from MSFT only; all three series share 2 dates.
    i_rows[0] = [_row("2026-01-02", 200.0), _row("2026-01-05", 220.0)]

    snapshot = build_comparison_snapshot(
        provider_label="OFFLINE_FIXTURE",
        period_label="1y",
        interval_label="1d",
        benchmark_meta=b_meta,
        benchmark_rows=b_rows,
        instruments_meta=i_meta,
        instruments_rows=i_rows,
    )

    assert snapshot["dates_count"] == 2
    dates = [p["date"] for p in snapshot["base_100"]["SP500"]]
    assert dates == ["2026-01-02", "2026-01-05"]
    assert snapshot["instruments"][0]["period_return_pct"] == pytest.approx(10.0)
    assert snapshot["instruments"][0]["relative_performance_pts"] == pytest.approx(6.0)


@pytest.mark.parametrize("bad_count", [0, 1, 3])
def test_build_snapshot_rejects_invalid_instrument_count(
    bad_count: int,
) -> None:
    b_meta, b_rows, i_meta, i_rows = _valid_inputs()
    meta_slice = (i_meta + [{"ticker": "GOOGL", "name": "Alphabet"}])[:bad_count]
    rows_slice = (i_rows + [[_row("2026-01-02", 10.0)]])[:bad_count]

    with pytest.raises(ValueError):
        build_comparison_snapshot(
            provider_label="OFFLINE_FIXTURE",
            period_label="1y",
            interval_label="1d",
            benchmark_meta=b_meta,
            benchmark_rows=b_rows,
            instruments_meta=meta_slice,
            instruments_rows=rows_slice,
        )


def test_build_snapshot_rejects_mismatched_instrument_lengths() -> None:
    b_meta, b_rows, i_meta, i_rows = _valid_inputs()
    with pytest.raises(ValueError):
        build_comparison_snapshot(
            provider_label="OFFLINE_FIXTURE",
            period_label="1y",
            interval_label="1d",
            benchmark_meta=b_meta,
            benchmark_rows=b_rows,
            instruments_meta=i_meta,
            instruments_rows=i_rows[:1],
        )


def test_build_snapshot_rejects_duplicate_tickers() -> None:
    b_meta, b_rows, i_meta, i_rows = _valid_inputs()
    i_meta[0] = {"ticker": "SP500", "name": "Duplicate"}

    with pytest.raises(ValueError):
        build_comparison_snapshot(
            provider_label="OFFLINE_FIXTURE",
            period_label="1y",
            interval_label="1d",
            benchmark_meta=b_meta,
            benchmark_rows=b_rows,
            instruments_meta=i_meta,
            instruments_rows=i_rows,
        )


def test_build_snapshot_rejects_empty_and_invalid_series() -> None:
    b_meta, b_rows, i_meta, i_rows = _valid_inputs()

    with pytest.raises(ValueError):
        build_comparison_snapshot("OFFLINE_FIXTURE", "1y", "1d", b_meta, [], i_meta, i_rows)

    with pytest.raises(ValueError):
        build_comparison_snapshot(
            "OFFLINE_FIXTURE",
            "1y",
            "1d",
            b_meta,
            [_row("2026-01-02", 100.0)],
            i_meta,
            i_rows,
        )

    with pytest.raises(ValueError):
        build_comparison_snapshot(
            "OFFLINE_FIXTURE",
            "1y",
            "1d",
            b_meta,
            [_row("2026-01-02", -10.0), _row("2026-01-05", 100.0)],
            i_meta,
            i_rows,
        )

    with pytest.raises(ValueError):
        build_comparison_snapshot(
            "OFFLINE_FIXTURE",
            "1y",
            "1d",
            b_meta,
            [_row("2026-02-01", 100.0), _row("2026-02-02", 102.0)],
            i_meta,
            i_rows,
        )


def test_import_main_has_no_side_effects(
    capsys: pytest.CaptureFixture[str],
) -> None:
    importlib.reload(main)
    captured = capsys.readouterr()
    assert captured.out == ""
    assert captured.err == ""


def test_main_runs_offline_snapshot(
    capsys: pytest.CaptureFixture[str],
) -> None:
    exit_code = main.main()
    captured = capsys.readouterr()
    assert exit_code == 0
    assert "MarketPulse" in captured.out
    assert "OFFLINE_FIXTURE" in captured.out
