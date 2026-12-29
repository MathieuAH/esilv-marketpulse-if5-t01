#!/usr/bin/env bash
set -euo pipefail

# Move to the repository root regardless of the caller directory
cd "$(dirname "$0")/.."

echo "=== MarketPulse setup ==="

# Create virtual environment if needed
if [ ! -d ".venv" ]; then
    python3 -m venv .venv
fi

# Activate virtual environment
source .venv/bin/activate

# Install dependencies
echo "=== Installing dependencies ==="
python -m pip install --upgrade pip
python -m pip install -r requirements.txt

# Code quality checks
echo "=== Ruff lint ==="
ruff check .

echo "=== Ruff format ==="
ruff format --check .

# Unit tests
echo "=== Running tests ==="
pytest -q

# Launch the MarketPulse CLI (offline comparison snapshot)
echo "=== Running MarketPulse CLI ==="
PYTHONPATH=src python src/app/dashboard.py
