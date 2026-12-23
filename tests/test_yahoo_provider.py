from datetime import datetime
from unittest.mock import patch

import pytest

from data.yahoo_provider import (
    DEFAULT_SYMBOL_MAP,
    fetch_yahoo_series,
)


class FakeHistory:
    """Simulates the DataFrame returned by Yahoo Finance."""

    def __init__(self, rows):
        self.rows = rows
        self.empty = len(rows) == 0

    def iterrows(self):
        yield from self.rows


@pytest.fixture
def fake_history():
    """Returns simulated Yahoo Finance historical data."""

    return FakeHistory(
        [
            (
                datetime(2024, 1, 2),
                {
                    "Open": 100.0,
                    "High": 105.0,
                    "Low": 99.0,
                    "Close": 103.0,
                    "Volume": 1000,
                },
            ),
            (
                datetime(2024, 1, 1),
                {
                    "Open": 95.0,
                    "High": 101.0,
                    "Low": 94.0,
                    "Close": 100.0,
                    "Volume": 1200,
                },
            ),
        ]
    )


def test_default_symbol_map():
    """Check the default Yahoo Finance symbol mapping."""

    assert DEFAULT_SYMBOL_MAP == {
        "SP500": "^GSPC",
        "NASDAQ": "^IXIC",
        "CAC40": "^FCHI",
    }


def test_fetch_yahoo_series_success(fake_history):
    """Check data retrieval, conversion and canonical normalization."""

    with patch("data.yahoo_provider.yf.Ticker") as mock_ticker:
        mock_ticker.return_value.history.return_value = fake_history

        result = fetch_yahoo_series(
            provider_symbol="^GSPC",
            canonical_ticker="SP500",
        )

    assert len(result) == 2

    # Check chronological sorting.
    assert result[0]["date"] == "2024-01-01"
    assert result[1]["date"] == "2024-01-02"

    # Check canonical ticker.
    assert all(row["ticker"] == "SP500" for row in result)

    # Check canonical fields and values.
    assert result[0]["open"] == 95.0
    assert result[0]["high"] == 101.0
    assert result[0]["low"] == 94.0
    assert result[0]["close"] == 100.0
    assert result[0]["volume"] == 1200

    assert list(result[0].keys()) == [
        "date",
        "ticker",
        "open",
        "high",
        "low",
        "close",
        "volume",
    ]


def test_fetch_yahoo_series_parameters(fake_history):
    """Check that the requested parameters are forwarded to Yahoo Finance."""

    with patch("data.yahoo_provider.yf.Ticker") as mock_ticker:
        mock_ticker.return_value.history.return_value = fake_history

        fetch_yahoo_series(
            provider_symbol="^GSPC",
            canonical_ticker="SP500",
            period="5y",
            interval="1wk",
            auto_adjust=True,
        )

        mock_ticker.assert_called_once_with("^GSPC")

        mock_ticker.return_value.history.assert_called_once_with(
            period="5y",
            interval="1wk",
            auto_adjust=True,
        )


def test_fetch_yahoo_series_empty_history():
    """Check that an empty Yahoo Finance response raises ValueError."""

    empty_history = FakeHistory([])

    with patch("data.yahoo_provider.yf.Ticker") as mock_ticker:
        mock_ticker.return_value.history.return_value = empty_history

        with pytest.raises(ValueError, match="No Yahoo Finance data returned"):
            fetch_yahoo_series("^GSPC", "SP500")


def test_fetch_yahoo_series_none_history():
    """Check that a None response raises ValueError."""

    with patch("data.yahoo_provider.yf.Ticker") as mock_ticker:
        mock_ticker.return_value.history.return_value = None

        with pytest.raises(ValueError, match="No Yahoo Finance data returned"):
            fetch_yahoo_series("^GSPC", "SP500")


def test_fetch_yahoo_series_invalid_data():
    """Check that invalid data is rejected by canonical normalization."""

    invalid_history = FakeHistory(
        [
            (
                datetime(2024, 1, 1),
                {
                    "Open": float("nan"),
                    "High": 101.0,
                    "Low": 94.0,
                    "Close": 100.0,
                    "Volume": 1200,
                },
            )
        ]
    )

    with patch("data.yahoo_provider.yf.Ticker") as mock_ticker:
        mock_ticker.return_value.history.return_value = invalid_history

        with pytest.raises(ValueError, match="Non-finite value"):
            fetch_yahoo_series("^GSPC", "SP500")
