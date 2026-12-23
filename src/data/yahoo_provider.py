from typing import Any

import yfinance as yf

from data.schema import normalize_records

DEFAULT_SYMBOL_MAP: dict[str, str] = {
    "SP500": "^GSPC",
    "NASDAQ": "^IXIC",
    "CAC40": "^FCHI",
}


def fetch_yahoo_series(
    provider_symbol: str,
    canonical_ticker: str,
    period: str = "1y",
    interval: str = "1d",
    auto_adjust: bool = False,
) -> list[dict[str, Any]]:
    """Fetch and normalize historical data from Yahoo Finance."""

    history = yf.Ticker(provider_symbol).history(
        period=period,
        interval=interval,
        auto_adjust=auto_adjust,
    )

    if history is None or history.empty:
        raise ValueError(f"No Yahoo Finance data returned for '{provider_symbol}'.")

    raw_rows: list[dict[str, Any]] = []

    for idx, row in history.iterrows():
        raw_rows.append(
            {
                "date": idx.strftime("%Y-%m-%d"),
                "open": row["Open"],
                "high": row["High"],
                "low": row["Low"],
                "close": row["Close"],
                "volume": row["Volume"],
            }
        )

    return normalize_records(
        raw_rows,
        canonical_ticker=canonical_ticker,
    )
