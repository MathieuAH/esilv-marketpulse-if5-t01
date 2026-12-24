import math
from collections.abc import Mapping, Sequence
from datetime import date


def align_series(
    series: Mapping[str, Sequence[dict]],
) -> dict[str, list[dict]]:
    """
    Align financial time series on their common dates.

    Each observation must contain a date and a closing price.
    Returns chronologically sorted observations.
    """

    if not series:
        raise ValueError("At least one series is required")

    date_sets = []
    validated = {}

    for ticker, rows in series.items():
        if not isinstance(ticker, str) or not ticker.strip():
            raise ValueError("Invalid ticker")

        if not rows:
            raise ValueError(f"Empty series for {ticker}")

        observations = {}

        for row in rows:
            if not isinstance(row, dict):
                raise TypeError("Each observation must be a dictionary")

            if "date" not in row or "close" not in row:
                raise ValueError("Missing date or close field")

            raw_date = row["date"]

            if not isinstance(raw_date, str):
                raise ValueError("Date must be a string")

            try:
                parsed_date = date.fromisoformat(raw_date)
            except ValueError as exc:
                raise ValueError(f"Invalid date: {raw_date}") from exc

            close = row["close"]

            if (
                isinstance(close, bool)
                or not isinstance(close, (int, float))
                or not math.isfinite(close)
                or close <= 0
            ):
                raise ValueError(f"Invalid closing price for {ticker}: {close}")

            normalized_date = parsed_date.isoformat()

            if normalized_date in observations:
                raise ValueError(f"Duplicate date for {ticker}: {normalized_date}")

            observations[normalized_date] = row

        validated[ticker] = observations
        date_sets.append(set(observations))

    common_dates = set.intersection(*date_sets)

    if not common_dates:
        raise ValueError("No common dates across series")

    sorted_dates = sorted(common_dates)

    return {
        ticker: [observations[d] for d in sorted_dates]
        for ticker, observations in validated.items()
    }


def period_return(rows: Sequence[dict]) -> float:
    """
    Calculate the cumulative return of a financial time series.

    Returns the percentage change between the first and last
    closing prices.
    """

    if not rows:
        raise ValueError("Cannot calculate return on an empty series")

    if len(rows) < 2:
        raise ValueError("At least two observations are required")

    for row in rows:
        if not isinstance(row, dict):
            raise TypeError("Each observation must be a dictionary")

        if "close" not in row:
            raise ValueError("Missing close field")

        close = row["close"]

        if (
            isinstance(close, bool)
            or not isinstance(close, (int, float))
            or not math.isfinite(close)
            or close <= 0
        ):
            raise ValueError(f"Invalid closing price: {close}")

    first_price = rows[0]["close"]
    last_price = rows[-1]["close"]

    return (last_price / first_price - 1) * 100


def normalize_base100(rows: Sequence[dict]) -> list[float]:
    """
    Normalize a financial time series to a base-100 index.

    The first observation is always normalized to 100.
    """

    if not rows:
        raise ValueError("Cannot normalize an empty series")

    prices = []

    for row in rows:
        if not isinstance(row, dict):
            raise TypeError("Each observation must be a dictionary")

        if "close" not in row:
            raise ValueError("Missing close field")

        close = row["close"]

        if (
            isinstance(close, bool)
            or not isinstance(close, (int, float))
            or not math.isfinite(close)
            or close <= 0
        ):
            raise ValueError(f"Invalid closing price: {close}")

        prices.append(close)

    initial_price = prices[0]

    return [(price / initial_price) * 100 for price in prices]


def relative_performance(
    asset_rows: Sequence[dict],
    benchmark_rows: Sequence[dict],
) -> float:
    """
    Calculate relative performance against a benchmark.

    Returns the difference between asset and benchmark
    cumulative returns, expressed in percentage points.
    """

    aligned = align_series(
        {
            "asset": asset_rows,
            "benchmark": benchmark_rows,
        }
    )

    asset_return = period_return(aligned["asset"])
    benchmark_return = period_return(aligned["benchmark"])

    return asset_return - benchmark_return
