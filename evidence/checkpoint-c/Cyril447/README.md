# Checkpoint C Evidence — Cyril (`Cyril447`)

## Final Delivery Pull Request

- **Reproducible run script and final documentation** (`scripts/run.sh`, `README.md`, `docs/PROJECT_SCOPE.md`, `evidence/`)
  - Branch: `feature/issue-11-reproducible-run-docs`
  - Issue: `#21` / PR: *(add PR link once opened)*

## Reproducible Run Verification

- Target commands from a clean clone (Linux / Codespaces / WSL):
  - `chmod +x scripts/run.sh`
  - `./scripts/run.sh` (creates/activates `.venv`, installs `requirements.txt`, runs `ruff check .`, `ruff format --check .`, `pytest -q`, and executes `python src/main.py`)
- Status: Files added through the GitHub web interface due to monthly Codespaces quota exhaustion; executable permission (`chmod +x`) and full bash run to be verified by a teammate before merging.

## Technical Code Reviews

- *(To be completed with links to technical code reviews completed before the final merge.)*

## Screenshots

- Upload clean-clone terminal execution screenshots and the Dash dashboard screenshot (`src/app/dashboard.py`) in this folder.
- No secrets, tokens, API keys, or unauthorized licensed Bloomberg data are included.
