import json
from pathlib import Path
from typing import Any

from app.snapshot import build_comparison_snapshot

DEFAULT_FIXTURE_PATH = (
    Path(__file__).resolve().parents[1] / "data" / "sample" / "offline_fixture.json"
)

DEFAULT_NAMES: dict[str, str] = {
    "NASDAQ": "NASDAQ Composite",
    "SP500": "S&P 500",
    "CAC40": "CAC 40",
    "MSFT": "Microsoft",
    "NVDA": "NVIDIA",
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
