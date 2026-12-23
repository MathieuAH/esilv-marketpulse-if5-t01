"""Bloomberg access labels and local sample loading for MarketPulse."""

import json
from pathlib import Path
from typing import Any

from data.schema import normalize_records

ALLOWED_MODES = ("LIVE", "APPROVED_SAMPLE")

# Keys in the project sample file, mapped to the input of normalize_records.
FIELD_MAPPING = {
    "observation_date": "date",
    "open_value": "open",
    "high_value": "high",
    "low_value": "low",
    "close_value": "close",
    "volume_value": "volume",
}


def get_bloomberg_label(access_mode: str) -> str:
    """Validate the mode and return its display label without opening a connection."""
    if access_mode not in ALLOWED_MODES:
        raise ValueError(f"Invalid Bloomberg access mode: {access_mode!r}")

    if access_mode == "LIVE":
        return "Bloomberg - LIVE"
    return "Bloomberg stage - APPROVED_SAMPLE"


def load_approved_sample_series(
    sample_path: Path,
    provider_identifier: str,
    canonical_ticker: str,
) -> list[dict[str, Any]]:
    """Read one series from a local sample and return canonical rows sorted by date."""
    if not isinstance(provider_identifier, str) or not provider_identifier.strip():
        raise ValueError("A Bloomberg provider identifier is required.")

    try:
        payload = json.loads(sample_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid JSON in Bloomberg sample: {sample_path}") from exc

    if not isinstance(payload, dict) or not isinstance(payload.get("series"), list):
        raise ValueError("Expected a Bloomberg sample with a 'series' list.")
    if payload.get("access_mode", "APPROVED_SAMPLE") != "APPROVED_SAMPLE":
        raise ValueError("A local Bloomberg sample must use APPROVED_SAMPLE.")

    selected = None
    for series in payload["series"]:
        if not isinstance(series, dict) or not isinstance(series.get("provider_identifier"), str):
            raise ValueError("Each Bloomberg series must have a provider_identifier.")
        if series["provider_identifier"] == provider_identifier:
            if selected is not None:
                raise ValueError(f"Duplicate Bloomberg series: {provider_identifier}")
            selected = series

    if selected is None:
        raise ValueError(f"Bloomberg series not found: {provider_identifier}")

    observations = selected.get("observations")
    if not isinstance(observations, list) or not observations:
        raise ValueError(f"Missing or empty observations for {provider_identifier}.")

    raw_rows = []
    for index, observation in enumerate(observations):
        if not isinstance(observation, dict):
            raise ValueError(f"Invalid Bloomberg observation at index {index}.")
        try:
            row = {target: observation[source] for source, target in FIELD_MAPPING.items()}
        except KeyError as exc:
            raise ValueError(f"Missing field {exc} in Bloomberg observation {index}.") from exc
        raw_rows.append(row)

    return normalize_records(raw_rows, canonical_ticker=canonical_ticker)
