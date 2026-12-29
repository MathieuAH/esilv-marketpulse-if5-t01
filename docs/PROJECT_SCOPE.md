# Initial Project Specifications — MarketPulse

## 1. Team and Roles

- **GitHub repository:** https://github.com/MathieuAH/esilv-marketpulse-if5-t01
- **Team members:** Lucas (`Luc4sESILV`), Mathieu (`MathieuAH`), Cyril (`Cyril447`), and William (`Willi974`).
- **Validation status:** Pending instructor approval.

## 2. Financial Objective

Compare two distinct financial instruments against a common benchmark index over the same period in order to assess their relative performance and resilience to market movements.

## 3. Investment Universe and Tickers

- **Benchmark index:** CAC 40.
- **Instrument A:** BNP.
- **Instrument B:** Société Générale.
- **Scope rule:** `AAPL` is excluded from the final project instruments.
- **Primary data source:** Yahoo Finance through `yfinance`.
- **Additional data source:** Bloomberg, subject to authorized access (`LIVE` or `APPROVED_SAMPLE`).

Data must be identified according to its origin:

- `LIVE`: data retrieved directly from a data provider.
- `APPROVED_SAMPLE`: approved sample data used for testing.

Test samples must not be presented as LIVE data acquisitions. Note that `data/sample/offline_fixture.json` uses `NASDAQ`, `MSFT`, and `NVDA` solely as a non-live sample dataset for deterministic offline testing.

## 4. Historical Period, Frequency and Missing Data

- **Target historical period:** one year.
- **Frequency:** daily (`1d`).
- **Alignment:** strict alignment using dates common to all three time series.
- **Missing data:** explicit exclusions or error messages whenever data is missing or unavailable.

The objective is to ensure consistent comparisons between both financial instruments and their benchmark index.

## 5. KPIs, Charts and Interactions

### Key Performance Indicators

- Cumulative returns for all three time series.
- Performance differences relative to the benchmark, expressed in percentage points.

### Visualization

- Base-100 normalized performance comparison chart.

### Interactions

- Selection of time series and performance metrics.
- Explicit handling of errors and unavailable data.

## 6. Backlog and Git Governance

- Branch naming convention: `feature/issue-<N>-<slug>`.
- Feature branches must be created from an up-to-date `main` branch.
- Every Pull Request must be linked to its corresponding Issue using `Closes #<N>`.
- A code review by a different team member is mandatory before merging.
- Features are integrated into `main` only after approval and passing automated checks.

## 7. Reproducibility and Risks

### Installation

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

### Code Quality and Testing

```bash
ruff check .
ruff format --check .
pytest -q
```

### Application Launch

```bash
chmod +x scripts/run.sh
./scripts/run.sh
```

### Identified Risks

- Temporary unavailability of the external data provider.
- Missing data or incomplete historical records.
- Dependence on authorized access to Bloomberg.
- Use of a cache or offline sample datasets as fallback solutions.
- Secrets, credentials, and unauthorized raw data must not be committed to the Git repository.
