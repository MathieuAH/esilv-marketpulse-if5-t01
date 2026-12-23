import json
from pathlib import Path

import pytest

from data.cache import load_series_cache, save_series_cache

CANONICAL_KEYS = {"date", "ticker", "open", "high", "low", "close", "volume"}
FIXTURE_PATH = Path(__file__).resolve().parents[1] / "data" / "sample" / "offline_fixture.json"


def _sample_rows() -> list[dict[str, object]]:
    return [
        {
            "date": "2026-01-02",
            "ticker": "MSFT",
            "open": 420.0,
            "high": 425.0,
            "low": 418.0,
            "close": 424.0,
            "volume": 20000000,
        },
        {
            "date": "2026-01-05",
            "ticker": "MSFT",
            "open": 425.0,
            "high": 432.0,
            "low": 424.0,
            "close": 430.0,
            "volume": 21500000,
        },
    ]


def test_save_and_load_cache_creates_dir_and_round_trips(tmp_path: Path) -> None:
    cache_dir = tmp_path / "nested" / "cache"
    rows = _sample_rows()

    target = save_series_cache("MSFT", rows, cache_dir)

    assert target.exists()
    assert target.suffix == ".json"
    assert not list(cache_dir.glob("*.tmp"))
    assert load_series_cache("MSFT", cache_dir) == rows


def test_save_series_cache_rejects_empty_rows(tmp_path: Path) -> None:
    with pytest.raises(ValueError):
        save_series_cache("MSFT", [], tmp_path)


def test_load_series_cache_missing_file_raises(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError):
        load_series_cache("UNKNOWN", tmp_path)


@pytest.mark.parametrize(
    "content",
    [
        "",
        "{broken json",
        "[]",
        json.dumps({"ticker": "MSFT", "rows": []}),
        json.dumps({"ticker": "MSFT", "rows": "invalid"}),
    ],
)
def test_load_series_cache_invalid_or_empty_raises(
    tmp_path: Path,
    content: str,
) -> None:
    bad_file = tmp_path / "MSFT.json"
    bad_file.write_text(content, encoding="utf-8")

    with pytest.raises(ValueError):
        load_series_cache("MSFT", tmp_path)


def test_offline_fixture_is_valid_and_excludes_aapl(tmp_path: Path) -> None:
    payload = json.loads(FIXTURE_PATH.read_text(encoding="utf-8"))

    assert payload["source"] == "OFFLINE_FIXTURE"
    assert isinstance(payload["series"], dict)
    assert len(payload["series"]) == 3
    assert "AAPL" not in payload["series"]

    for ticker, rows in payload["series"].items():
        assert len(rows) >= 2
        for row in rows:
            assert set(row.keys()) == CANONICAL_KEYS
        save_series_cache(ticker, rows, tmp_path)
        assert load_series_cache(ticker, tmp_path) == rows
