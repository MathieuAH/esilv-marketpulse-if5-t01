# Issue #10 - Financial Analytics Core

**Developer:** Mathieu Antunes-Holué  
**Reviewers:** Cyril and William  
**Branch:** `feature/issue-10-financial-analytics`

## 1. Objective

The objective of this feature was to implement the financial analytics
functions used by MarketPulse to compare the performance of financial
instruments against a benchmark.

The main challenge was to ensure that all calculations were performed
over the same observation period, even when financial instruments had
different trading dates.

The implementation uses pure Python, without external financial
libraries or network dependencies.

## 2. Implementation

The analytics module was implemented in:

`src/analytics/metrics.py`

It contains four main functions.

### 2.1. align_series()

This function aligns multiple financial time series using the exact
intersection of their observation dates.

For example:

```python
aapl = [
    {"date": "2026-01-05", "close": 100},
    {"date": "2026-01-06", "close": 105},
    {"date": "2026-01-07", "close": 110},
]

msft = [
    {"date": "2026-01-05", "close": 200},
    {"date": "2026-01-07", "close": 210},
]
```

The common dates are:

```text
2026-01-05
2026-01-07
```

The observation from January 6 is excluded because it is not
available for both instruments.

The function also validates dates, closing prices and duplicate
observations.

### 2.2. period_return()

This function calculates the cumulative return between the first
and last observations.

The formula is:

**R = (P_final / P_initial - 1) × 100**

For example, if an asset increases from 100 to 115:

**R = (115 / 100 - 1) × 100 = 15%**

The function rejects empty series, insufficient observations,
invalid prices and non-finite values.

### 2.3. normalize_base100()

This function converts closing prices into a base-100 index.

The formula is:

**Index(t) = 100 × P(t) / P(0)**

For example:

```python
prices = [200, 210, 220]
```

The normalized values are:

```python
[100.0, 105.0, 110.0]
```

This transformation makes it possible to compare financial
instruments with different initial prices.

### 2.4. relative_performance()

This function measures the performance difference between an asset
and its benchmark.

The formula is:

**Relative performance = Asset return - Benchmark return**

For example:

- Asset return: +15%
- Benchmark return: +8%
- Relative performance: +7 percentage points

The function first aligns both series on their common dates,
then calculates their cumulative returns.

This ensures that both instruments are compared over the same period.

## 3. Technical Choices

Several implementation choices were made to improve reliability.

**Strict date alignment**

Only dates available in every series are retained.
Missing dates are not artificially filled.

**Input validation**

The functions reject invalid closing prices, including negative
values, zero, NaN and infinity.

**Code reuse**

The relative performance function reuses `align_series()` and
`period_return()` instead of duplicating calculations.

**Pure Python**

The module does not require NumPy, Pandas or network access.

## 4. Unit Testing

Unit tests were implemented in:

`tests/test_metrics.py`

A total of 19 deterministic tests were successfully executed.

The tests cover:

- Alignment with missing dates.
- Empty financial series.
- Series without common dates.
- Positive, negative and zero returns.
- Invalid closing prices.
- Base-100 normalization.
- Relative performance calculations.
- Insufficient common observations.

The tests were executed using:

```bash
PYTHONPATH=src python -m pytest tests/test_metrics.py -q
```

Result:

```text
19 passed
```

## 5. Code Quality

The implementation was checked using Ruff.

```bash
ruff check .
ruff format --check .
```

Both checks passed after correcting import organization.

The complete MarketPulse test suite was also executed successfully.

## 6. Git Workflow

Development was performed on the dedicated branch:

`feature/issue-10-financial-analytics`

The following files were added:

- `src/analytics/metrics.py`
- `tests/test_metrics.py`

The changes were committed with the message:

```text
feat: implement financial analytics core
```

A Pull Request was opened for review by Cyril and William.

## 7. Conclusion

This feature provides the financial calculation functions required
by MarketPulse to compare instruments against a benchmark.

The implementation focuses on consistency, input validation,
reproducibility and code reuse.

It also provides a tested foundation for the comparison snapshot
and dashboard components developed in other features.