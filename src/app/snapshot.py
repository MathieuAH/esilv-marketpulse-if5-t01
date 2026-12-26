from collections.abc import Mapping, Sequence
from typing import Any

from analytics.metrics import (
    align_series,
    normalize_base100,
    period_return,
    relative_performance,
)


def _require_text(value: Any, label: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"Expected a non-empty string for {label}.")
    return value.strip()


def _validate_meta(meta: Mapping[str, str], role: str) -> tuple[str, str]:
    if not isinstance(meta, Mapping):
        raise ValueError(f"Metadata for {role} must be a mapping.")
    ticker = _require_text(meta.get("ticker"), f"{role} ticker")
    name = _require_text(meta.get("name"), f"{role} name")
    return ticker, name


def _build_base100_points(
    ticker: str,
    rows: Sequence[dict[str, Any]],
) -> list[dict[str, Any]]:
    values = normalize_base100(rows)
    return [
        {"date": row["date"], "ticker": ticker, "value": round(float(val), 4)}
        for row, val in zip(rows, values, strict=True)
    ]


def build_comparison_snapshot(
    provider_label: str,
    period_label: str,
    interval_label: str,
    benchmark_meta: Mapping[str, str],
    benchmark_rows: Sequence[dict[str, Any]],
    instruments_meta: Sequence[Mapping[str, str]],
    instruments_rows: Sequence[Sequence[dict[str, Any]]],
) -> dict[str, Any]:
    """Build a shared snapshot comparing one benchmark and two instruments."""
    provider = _require_text(provider_label, "provider_label")
    period = _require_text(period_label, "period_label")
    interval = _require_text(interval_label, "interval_label")

    if isinstance(instruments_meta, (str, bytes)) or isinstance(instruments_rows, (str, bytes)):
        raise ValueError("Instruments metadata and rows must be sequences.")

    if len(instruments_meta) != 2 or len(instruments_rows) != 2:
        raise ValueError("Exactly one benchmark and two instruments are required.")

    bench_ticker, bench_name = _validate_meta(benchmark_meta, "benchmark")
    inst_a_ticker, inst_a_name = _validate_meta(instruments_meta[0], "instrument 1")
    inst_b_ticker, inst_b_name = _validate_meta(instruments_meta[1], "instrument 2")

    if len({bench_ticker, inst_a_ticker, inst_b_ticker}) != 3:
        raise ValueError("Benchmark and instrument tickers must be distinct.")

    aligned = align_series(
        {
            bench_ticker: benchmark_rows,
            inst_a_ticker: instruments_rows[0],
            inst_b_ticker: instruments_rows[1],
        }
    )

    aligned_bench = aligned[bench_ticker]
    bench_ret = period_return(aligned_bench)
    base_100: dict[str, list[dict[str, Any]]] = {
        bench_ticker: _build_base100_points(bench_ticker, aligned_bench)
    }

    summaries: list[dict[str, Any]] = []
    for ticker, name in (
        (inst_a_ticker, inst_a_name),
        (inst_b_ticker, inst_b_name),
    ):
        inst_rows = aligned[ticker]
        inst_ret = period_return(inst_rows)
        rel_perf = relative_performance(inst_rows, aligned_bench)
        summaries.append(
            {
                "ticker": ticker,
                "name": name,
                "period_return_pct": round(inst_ret, 2),
                "relative_performance_pts": round(rel_perf, 4),
            }
        )
        base_100[ticker] = _build_base100_points(ticker, inst_rows)

    return {
        "provider": provider,
        "period": period,
        "interval": interval,
        "dates_count": len(aligned_bench),
        "benchmark": {
            "ticker": bench_ticker,
            "name": bench_name,
            "period_return_pct": round(bench_ret, 2),
        },
        "instruments": summaries,
        "base_100": base_100,
    }
