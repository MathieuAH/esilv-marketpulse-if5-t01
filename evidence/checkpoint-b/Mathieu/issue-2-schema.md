# Issue #2 - Canonical Data Schema and Series Validation

**Developer:** Mathieu Antunes-Holué  
**Reviewers:** Cyril and William  
**Branch:** `feature/issue-2-canonical-schema`

## 1. Objective

The objective of this feature was to define a common data structure
for financial market observations in MarketPulse.

Since financial data can come from different providers, such as
Yahoo Finance or Bloomberg, a canonical schema was needed to ensure
that all observations follow the same format before being used
by the analytics module.

The implementation also focuses on data validation and consistency.

## 2. Canonical Data Schema

The canonical schema contains exactly seven fields:

| Field | Type | Description |
|---|---|---|
| date | str | Observation date in ISO format |
| ticker | str | Financial instrument identifier |
| open | float | Opening price |
| high | float | Highest price |
| low | float | Lowest price |
| close | float | Closing price |
| volume | int | Trading volume |

The schema is defined in:

`src/data/schema.py`

A Python dataclass was used to represent each observation.

```python
@dataclass(frozen=True)
class CanonicalBar:
    date: str
    ticker: str
    open: float
    high: float
    low: float
    close: float
    volume: int
```

Using `frozen=True` prevents modification of the dataclass
attributes after an observation has been created.

## 3. Data Validation

Several validation rules were implemented to prevent invalid
financial data from entering the application.

### 3.1. Numerical Validation

The `_validate_float()` function validates numerical fields.

It rejects:

- Non-numeric values.
- Boolean values.
- NaN.
- Positive and negative infinity.

For example:

```python
math.isfinite(value)
```

is used to ensure that numerical values are finite.

### 3.2. Volume Validation

Trading volume must be a non-negative integer.

The `_validate_volume()` function rejects:

- Negative volumes.
- Fractional volumes.
- Non-finite values.

For example:

```python
volume = -100
```

raises a `ValueError`.

### 3.3. Date Validation

Dates are validated using Python's `datetime` module.

```python
parsed_date = date.fromisoformat(raw_date)
```

This prevents invalid calendar dates from being accepted.

Valid dates are converted into a consistent ISO format.

### 3.4. Missing Fields

Each observation must contain the required market data fields.

If a field is missing, the normalization function raises
an explicit exception.

For example, an observation without a closing price is rejected.

## 4. Data Normalization

The main function implemented was:

```python
normalize_records(raw_rows, canonical_ticker)
```

It performs the following operations:

1. Validates the ticker.
2. Checks the structure of incoming observations.
3. Verifies the required fields.
4. Validates dates.
5. Validates numerical values.
6. Creates canonical observations.
7. Sorts observations chronologically.
8. Returns normalized dictionaries.

For example, if observations are provided in the following order:

```text
2026-01-07
2026-01-05
2026-01-06
```

The function returns:

```text
2026-01-05
2026-01-06
2026-01-07
```

This ensures that downstream financial calculations receive
chronologically ordered observations.

## 5. Unit Testing

Unit tests were implemented in:

`tests/test_schema.py`

The tests cover:

- Correct canonical field names.
- Valid financial observations.
- NaN rejection.
- Infinity rejection.
- Chronological sorting.
- Missing fields.
- Invalid trading volumes.

The tests were executed using:

```bash
PYTHONPATH=src python -m pytest tests/test_schema.py -q
```

The tests passed successfully during development.

## 6. Code Quality

The implementation was checked using:

```bash
ruff check .
ruff format --check .
```

The objective was to maintain consistent formatting
and readable Python code.

## 7. Git Workflow

Development was performed on:

`feature/issue-2-canonical-schema`

The main files modified were:

- `src/data/schema.py`
- `src/data/__init__.py`
- `tests/test_schema.py`

The implementation was submitted through a Pull Request
for review by Cyril and William.

## 8. Conclusion

This feature establishes a common and validated market data format
for MarketPulse.

It ensures that observations from different data providers
can be processed consistently.

The canonical schema also provides a reliable foundation
for the financial analytics, caching and visualization
components of the application.