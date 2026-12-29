# Checkpoint B Evidence — Cyril (`Cyril447`)

## Implemented Features and Pull Requests

- **Local atomic cache & offline fixture** (`src/data/cache.py`, `data/sample/offline_fixture.json`, `tests/test_cache.py`)
  - Branch: `feature/issue-3-local-cache-fixture`
  - Issue: `#5` / PR: `#6`
  - Summary: Implemented atomic local JSON caching (temporary file write followed by replacement) to avoid corrupted cache files, explicit errors on missing or empty caches, unit tests, and a non-live offline sample fixture (`NASDAQ`, `MSFT`, `NVDA`).
- **Shared comparison snapshot & CLI** (`src/app/snapshot.py`, `src/main.py`, `tests/test_snapshot.py`)
  - Branch: `feature/issue-7-snapshot-cli`
  - Issue: `#13` / PR: `#14` (commit `8bcf7e5`)
  - Summary: Centralized the 1-benchmark / 2-instrument comparison snapshot reusing `align_series`, `period_return`, `normalize_base100`, and `relative_performance` from `src/analytics/metrics.py` without duplicating financial formulas, plus an offline CLI with silent import (`if __name__ == "__main__":`) and offline unit tests (73 tests passing with `pytest -q`).

## Technical Code Reviews and Opened Issues

- *(To be completed with links to PR reviews completed under `Cyril447` and opened issues, e.g., the Dash dashboard issue assigned to `Willi974`.)*

## Screenshots and Verification Notes

- Upload terminal execution screenshots (`pytest -q`, `python src/main.py`) in this folder via GitHub (`Add file` -> `Upload files`).
- No secrets, tokens, API keys, or unauthorized licensed Bloomberg data are included.
