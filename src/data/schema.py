from dataclasses import dataclass
from datetime import date
import math
from typing import Any


CANONICAL_KEYS = (
    "date",
    "ticker",
    "open",
    "high",
    "low",
    "close",
    "volume",
)


@dataclass(frozen=True)
class CanonicalBar:
    """Represents one normalized market observation."""

    date: str
    ticker: str
    open: float
    high: float
    low: float
    close: float
    volume: int

    def to_dict(self) -> dict[str, Any]:
        return {
            "date": self.date,
            "ticker": self.ticker,
            "open": self.open,
            "high": self.high,
            "low": self.low,
            "close": self.close,
            "volume": self.volume,
        }


def _validate_float(value: Any, field_name: str) -> float:
    """Validate and convert a numeric value."""

    if isinstance(value, bool):
        raise ValueError(f"Invalid type for '{field_name}'")

    try:
        number = float(value)
    except (TypeError, ValueError, OverflowError) as exc:
        raise ValueError(
            f"Invalid numeric value for '{field_name}': {value}"
        ) from exc

    if not math.isfinite(number):
        raise ValueError(
            f"Non-finite value for '{field_name}': {value}"
        )

    return number


def _validate_volume(value: Any) -> int:
    """Validate a non-negative integer volume."""

    number = _validate_float(value, "volume")

    if not number.is_integer() or number < 0:
        raise ValueError(
            f"Volume must be a non-negative integer: {value}"
        )

    return int(number)


def normalize_records(
    raw_rows: list[dict[str, Any]],
    canonical_ticker: str,
) -> list[dict[str, Any]]:
    """Validate, normalize and sort market observations."""

    if not isinstance(canonical_ticker, str):
        raise ValueError("Ticker must be a string")

    ticker = canonical_ticker.strip()

    if not ticker:
        raise ValueError("Ticker cannot be empty")

    if not isinstance(raw_rows, list):
        raise TypeError("raw_rows must be a list")

    normalized = []

    required_fields = {
        "date", "open", "high", "low", "close", "volume"
    }

    for index, row in enumerate(raw_rows):

        if not isinstance(row, dict):
            raise TypeError(f"Row {index} must be a dictionary")

        missing = required_fields - row.keys()

        if missing:
            raise ValueError(
                f"Missing fields in row {index}: {sorted(missing)}"
            )

        try:
            raw_date = row["date"]

            if not isinstance(raw_date, str):
                raise ValueError("Date must be a string")

            parsed_date = date.fromisoformat(raw_date)
            formatted_date = parsed_date.isoformat()

        except ValueError as exc:
            raise ValueError(
                f"Invalid date in row {index}: {row['date']}"
            ) from exc

        bar = CanonicalBar(
            date=formatted_date,
            ticker=ticker,
            open=_validate_float(row["open"], "open"),
            high=_validate_float(row["high"], "high"),
            low=_validate_float(row["low"], "low"),
            close=_validate_float(row["close"], "close"),
            volume=_validate_volume(row["volume"]),
        )

        normalized.append(bar)

    normalized.sort(key=lambda item: item.date)

    return [bar.to_dict() for bar in normalized]