# MarketPulse (`esilv-marketpulse-if5-t01`)

Python application for comparing two financial instruments against a common market benchmark over a shared historical period, delivered with a reproducible CLI snapshot and an interactive Dash dashboard.

## Objectives

- Retrieve, validate, and normalize market time series from a clean repository clone without secrets.
- Align all three series on common trading dates and compute consistent comparative KPIs.
- Keep data acquisition, financial analytics, snapshot building, and UI strictly separated.
- Provide automated quality checks, deterministic unit tests, CI/CD pipelines, and reproducible execution.

The project specifications are available in [`docs/PROJECT_SCOPE.md`](docs/PROJECT_SCOPE.md).

## Financial Universe

- **Benchmark:** CAC 40
- **Instrument A:** BNP
- **Instrument B:** Société Générale
- **Target period & frequency:** 1 year, daily (`1d`)
- **Rule:** AAPL is excluded from the final project instruments.

## Financial Performance Indicators

All three series are strictly aligned on their common dates before any calculation (`src/analytics/metrics.py`):

- **Cumulative period return (%):** `(last_close / first_close - 1) * 100`
- **Base-100 normalized series:** `(close / first_close) * 100` (starts at `100.0` on the first common date)
- **Relative performance vs benchmark (percentage points):** `instrument_return_pct - benchmark_return_pct`

Missing or invalid observations (non-finite values, non-positive closing prices, duplicate dates, or empty intersections) raise explicit `ValueError` exceptions instead of failing silently.

## Data Providers and Offline Sample Data

- **Yahoo Finance (`yfinance`)**: primary provider for historical market data (`src/data/yahoo_provider.py`).
- **Bloomberg (`src/data/bloomberg_provider.py`)**: supported only under authorized access, explicitly labeled `LIVE` or `APPROVED_SAMPLE`. Field mapping is documented in `docs/BLOOMBERG_FIELD_MAPPING.md`.
- **Local cache (`src/data/cache.py`)**: atomic local JSON cache (temporary file write followed by replacement) to prevent corrupted cache files.
- **Offline fixture (`data/sample/offline_fixture.json`)**: deterministic sample dataset allowing tests and CLI execution without external network access.

Offline sample data is explicitly labeled as non-live (`OFFLINE_FIXTURE (non-live sample data)`) and must never be presented as LIVE market data.

## Requirements

- Linux / macOS shell (or WSL on Windows for `scripts/run.sh`)
- Python 3.12
- Git

No API keys, credentials, or licensed raw files are required to install, test, or run the project.

## Installation

```bash
git clone [https://github.com/MathieuAH/esilv-marketpulse-if5-t01.git](https://github.com/MathieuAH/esilv-marketpulse-if5-t01.git)
cd esilv-marketpulse-if5-t01
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

## Running the Application

### Reproducible script (recommended)

```bash
chmod +x scripts/run.sh
./scripts/run.sh
```

The script moves to the repository root, creates `.venv` if missing, activates it, installs `requirements.txt`, runs `ruff check .`, `ruff format --check .`, and `pytest -q`, then executes `python src/main.py`. Because `set -euo pipefail` is enabled, execution stops immediately if any step fails.

### Manual CLI execution

```bash
python src/main.py
```

### Interactive Dash dashboard (optional)

```bash
PYTHONPATH=src python src/app/dashboard.py
```

Then open the local URL printed in the terminal (typically `http://127.0.0.1:8050`).

## Code Quality and Testing

Run these checks from the repository root:

```bash
ruff check .
ruff format --check .
pytest -q
```

All unit tests run deterministically without network access or secrets.

## Project Architecture

```text
.
├── .github/
│   └── workflows/          # Automated CI checks and SemVer release tagging
├── data/
│   └── sample/
│       └── offline_fixture.json
├── docs/
│   ├── BLOOMBERG_FIELD_MAPPING.md
│   └── PROJECT_SCOPE.md
├── evidence/
│   ├── checkpoint-b/
│   │   └── <github-username>/
│   └── checkpoint-c/
│       └── <github-username>/
├── scripts/
│   ├── next_version.sh     # SemVer version bump helper for releases
│   └── run.sh              # Reproducible Linux setup, check, and launch script
├── src/
│   ├── analytics/          # Pure alignment and financial KPI calculations
│   │   └── metrics.py
│   ├── app/                # Shared snapshot builder and Dash UI
│   │   ├── dashboard.py
│   │   └── snapshot.py
│   ├── data/               # Canonical schema, providers, and atomic cache
│   │   ├── bloomberg_provider.py
│   │   ├── cache.py
│   │   ├── schema.py
│   │   └── yahoo_provider.py
│   └── main.py             # Offline CLI entry point
├── tests/                  # Deterministic pytest suite
├── .gitignore
├── pyproject.toml
├── README.md
└── requirements.txt
```

## CI/CD Pipeline and Versioning

- GitHub Actions workflows in `.github/workflows/` automate linting (`ruff check .`, `ruff format --check .`), testing (`pytest -q`), and semantic version tagging on merges to `main` using `scripts/next_version.sh`.
- Commits follow Conventional Commits (`fix:` -> patch, `feat:` -> minor, `feat!:` -> major) to derive SemVer annotated tags.
- Every change goes through a dedicated branch (`feature/issue-<N>-<slug>`), a Pull Request linked with `Closes #<N>`, mandatory review by a distinct team member, and green checks before merging.

## Troubleshooting

- **`Permission denied` when running `./scripts/run.sh`:** run `chmod +x scripts/run.sh`, then re-run `./scripts/run.sh`.
- **`\r: command not found` or bad interpreter error (Windows line endings):** convert `scripts/run.sh` from CRLF to LF (e.g., `sed -i 's/\r$//' scripts/run.sh` or switch the ending to `LF` in VS Code).
- **`source: .venv/bin/activate: No such file or directory`:** run the script inside Linux, Codespaces, or WSL; on native Windows PowerShell use `.venv\Scripts\Activate.ps1`.
- **`ModuleNotFoundError` when launching the dashboard:** run from the repository root with `PYTHONPATH=src python src/app/dashboard.py`.
- **`ruff` or `pytest` command not found:** ensure `.venv` is activated and dependencies were installed via `python -m pip install -r requirements.txt` (if missing from `requirements.txt`, install them explicitly with `python -m pip install ruff pytest`).
- **External provider unavailable or rate-limited:** run `python src/main.py` to execute the offline snapshot using `data/sample/offline_fixture.json`.

## Known Limitations

- LIVE market data availability depends on external providers (Yahoo Finance) and authorized access (Bloomberg).
- Offline fixture data is provided solely for testing and reproducibility and does not reflect live prices.
- Indicators depend on the availability of common trading dates across all three series.
