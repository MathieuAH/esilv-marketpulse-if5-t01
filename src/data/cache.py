import json
import os
import tempfile
from pathlib import Path
from typing import Any


def save_series_cache(
    ticker: str,
    rows: list[dict[str, Any]],
    cache_dir: Path,
) -> Path:
    """Write a normalized market series to disk atomically."""
    if not rows:
        raise ValueError(f"Cannot cache an empty series for {ticker}.")

    cache_dir.mkdir(parents=True, exist_ok=True)
    target = cache_dir / f"{ticker}.json"
    fd, tmp_path = tempfile.mkstemp(
        dir=str(cache_dir),
        prefix=f".{ticker}_",
        suffix=".tmp",
    )
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump({"ticker": ticker, "rows": rows}, handle, indent=2)
        os.replace(tmp_path, target)
    except Exception:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)
        raise
    return target


def load_series_cache(ticker: str, cache_dir: Path) -> list[dict[str, Any]]:
    """Load a normalized market series from the local JSON cache."""
    target = cache_dir / f"{ticker}.json"
    if not target.exists():
        raise FileNotFoundError(f"Cache not found for {ticker}: {target}")

    try:
        payload = json.loads(target.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid JSON in cache for {ticker}: {target}") from exc

    if not isinstance(payload, dict):
        raise ValueError(f"Invalid cache structure for {ticker}: {target}")

    rows = payload.get("rows", [])
    if not isinstance(rows, list) or not rows:
        raise ValueError(f"Invalid or empty cache for {ticker}: {target}")
    return rows
