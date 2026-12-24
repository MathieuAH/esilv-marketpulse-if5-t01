"""Offline tests using synthetic observations only."""

import json
from pathlib import Path

import pytest

from data.bloomberg_provider import get_bloomberg_label, load_approved_sample_series
from data.schema import CANONICAL_KEYS


@pytest.fixture
def sample():
    """Two distinct series, with the requested observations in reverse order."""
    first = {
        "observation_date": "2026-01-02",
        "open_value": "100.5",
        "high_value": 105,
        "low_value": 99,
        "close_value": 103,
        "volume_value": "1200",
    }
    second = {**first, "observation_date": "2026-01-05", "close_value": 104}
    return {
        "access_mode": "APPROVED_SAMPLE",
        "series": [
            {"provider_identifier": "OTHER", "observations": [second]},
            {"provider_identifier": "DEMO US Equity", "observations": [second, first]},
        ],
    }


def write_sample(tmp_path: Path, payload: dict) -> Path:
    path = tmp_path / "sample.json"
    path.write_text(json.dumps(payload), encoding="utf-8")
    return path


def test_bloomberg_labels():
    assert get_bloomberg_label("LIVE") == "Bloomberg - LIVE"
    assert get_bloomberg_label("APPROVED_SAMPLE") == "Bloomberg stage - APPROVED_SAMPLE"


@pytest.mark.parametrize("mode", ["", "live", "UNKNOWN", None])
def test_invalid_mode(mode):
    with pytest.raises(ValueError, match="Invalid Bloomberg access mode"):
        get_bloomberg_label(mode)


def test_load_approved_sample_series(tmp_path, sample):
    path = write_sample(tmp_path, sample)
    rows = load_approved_sample_series(path, "DEMO US Equity", "DEMO")

    assert [row["date"] for row in rows] == ["2026-01-02", "2026-01-05"]
    assert tuple(rows[0]) == CANONICAL_KEYS
    assert rows[0] == {
        "date": "2026-01-02",
        "ticker": "DEMO",
        "open": 100.5,
        "high": 105.0,
        "low": 99.0,
        "close": 103.0,
        "volume": 1200,
    }
    assert rows[1]["close"] == 104.0
    assert rows[1]["ticker"] == "DEMO"


def test_sample_without_optional_mode(tmp_path, sample):
    del sample["access_mode"]
    path = write_sample(tmp_path, sample)
    assert len(load_approved_sample_series(path, "OTHER", "TEST")) == 1


def test_reject_live_file(tmp_path, sample):
    sample["access_mode"] = "LIVE"
    path = write_sample(tmp_path, sample)
    with pytest.raises(ValueError, match="APPROVED_SAMPLE"):
        load_approved_sample_series(path, "OTHER", "TEST")


def test_unknown_series(tmp_path, sample):
    path = write_sample(tmp_path, sample)
    with pytest.raises(ValueError, match="series not found: UNKNOWN"):
        load_approved_sample_series(path, "UNKNOWN", "TEST")


def test_duplicate_series(tmp_path, sample):
    sample["series"].append(sample["series"][0])
    path = write_sample(tmp_path, sample)
    with pytest.raises(ValueError, match="Duplicate Bloomberg series"):
        load_approved_sample_series(path, "OTHER", "TEST")


@pytest.mark.parametrize("observations", [None, [], {}, [None], [{}]])
def test_invalid_observations(tmp_path, sample, observations):
    sample["series"][0]["observations"] = observations
    path = write_sample(tmp_path, sample)
    with pytest.raises(ValueError, match="observation"):
        load_approved_sample_series(path, "OTHER", "TEST")


@pytest.mark.parametrize(
    ("field", "value", "message"),
    [
        ("observation_date", "2026-02-30", "Invalid date"),
        ("close_value", "NaN", "Non-finite"),
        ("volume_value", -1, "Volume"),
    ],
)
def test_canonical_validation(tmp_path, sample, field, value, message):
    sample["series"][0]["observations"][0][field] = value
    path = write_sample(tmp_path, sample)
    with pytest.raises(ValueError, match=message):
        load_approved_sample_series(path, "OTHER", "TEST")


@pytest.mark.parametrize("content", ["{broken", "[]", '{"series": {}}', '{"series": [null]}'])
def test_invalid_file(tmp_path, content):
    path = tmp_path / "bad.json"
    path.write_text(content, encoding="utf-8")
    with pytest.raises(ValueError, match="Bloomberg"):
        load_approved_sample_series(path, "OTHER", "TEST")


def test_missing_file(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_approved_sample_series(tmp_path / "missing.json", "OTHER", "TEST")
