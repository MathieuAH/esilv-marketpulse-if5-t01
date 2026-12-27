import json
from pathlib import Path
from typing import Any

from app.snapshot import build_comparison_snapshot
from data.yahoo_provider import DEFAULT_SYMBOL_MAP, fetch_yahoo_series

DEFAULT_FIXTURE_PATH = (
    Path(__file__).resolve().parents[1] / "data" / "sample" / "offline_fixture.json"
)

DEFAULT_NAMES: dict[str, str] = {
    "NASDAQ": "NASDAQ Composite",
    "SP500": "S&P 500",
    "CAC40": "CAC 40",
    "MSFT": "Microsoft",
    "NVDA": "NVIDIA",
    "BNP": "BNP Paribas",
    "SG": "Société Générale",
}


def load_offline_snapshot(
    fixture_path: Path = DEFAULT_FIXTURE_PATH,
) -> dict[str, Any]:
    """Load the offline sample fixture and return a comparison snapshot."""

    if not fixture_path.exists():
        raise FileNotFoundError(f"Offline fixture not found: {fixture_path}")

    try:
        payload = json.loads(fixture_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid JSON in offline fixture: {fixture_path}") from exc

    if not isinstance(payload, dict):
        raise ValueError("Offline fixture payload must be a JSON object.")

    series = payload.get("series")

    if not isinstance(series, dict) or len(series) != 3:
        raise ValueError("Offline fixture must contain exactly 1 benchmark and 2 instruments.")

    tickers = list(series.keys())
    bench_ticker = tickers[0]
    inst_tickers = tickers[1:]
    source = str(payload.get("source", "OFFLINE_FIXTURE"))

    return build_comparison_snapshot(
        provider_label=f"{source} (non-live sample data)",
        period_label="offline sample",
        interval_label="1d",
        benchmark_meta={
            "ticker": bench_ticker,
            "name": DEFAULT_NAMES.get(bench_ticker, bench_ticker),
        },
        benchmark_rows=series[bench_ticker],
        instruments_meta=[
            {
                "ticker": ticker,
                "name": DEFAULT_NAMES.get(ticker, ticker),
            }
            for ticker in inst_tickers
        ],
        instruments_rows=[series[ticker] for ticker in inst_tickers],
    )


def load_yahoo_snapshot(
    period: str = "1y",
    interval: str = "1d",
) -> dict[str, Any]:
    """Load a comparison snapshot using Yahoo Finance data."""

    benchmark_ticker = "CAC40"
    instrument_tickers = ["BNP", "SG"]

    # Fetch CAC 40 benchmark data
    benchmark_rows = fetch_yahoo_series(
        provider_symbol=DEFAULT_SYMBOL_MAP[benchmark_ticker],
        canonical_ticker=benchmark_ticker,
        period=period,
        interval=interval,
    )

    # Fetch BNP Paribas and Société Générale data
    instruments_rows = [
        fetch_yahoo_series(
            provider_symbol=provider_symbol,
            canonical_ticker=ticker,
            period=period,
            interval=interval,
        )
        for ticker, provider_symbol in [
            ("BNP", "BNP.PA"),
            ("SG", "GLE.PA"),
        ]
    ]

    return build_comparison_snapshot(
        provider_label="YAHOO_FINANCE",
        period_label=period,
        interval_label=interval,
        benchmark_meta={
            "ticker": benchmark_ticker,
            "name": DEFAULT_NAMES[benchmark_ticker],
        },
        benchmark_rows=benchmark_rows,
        instruments_meta=[
            {
                "ticker": ticker,
                "name": DEFAULT_NAMES[ticker],
            }
            for ticker in instrument_tickers
        ],
        instruments_rows=instruments_rows,
    )


def format_snapshot(snapshot: dict[str, Any]) -> str:
    """Format a comparison snapshot for terminal display."""

    bench = snapshot["benchmark"]

    lines = [
        "MarketPulse — Comparison Snapshot",
        f"Provider: {snapshot['provider']}",
        f"Period: {snapshot['period']} | Interval: {snapshot['interval']}",
        f"Common dates: {snapshot['dates_count']}",
        "",
        (f"Benchmark: {bench['name']} ({bench['ticker']}) {bench['period_return_pct']:+.2f}%"),
    ]

    for inst in snapshot["instruments"]:
        lines.append(
            f"- {inst['name']} ({inst['ticker']}): "
            f"{inst['period_return_pct']:+.2f}% "
            f"(vs benchmark: {inst['relative_performance_pts']:+.2f} pts)"
        )

    return "\n".join(lines)


def main() -> int:
    """Run the MarketPulse CLI using the offline comparison snapshot."""

    snapshot = load_offline_snapshot()
    print(format_snapshot(snapshot))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
