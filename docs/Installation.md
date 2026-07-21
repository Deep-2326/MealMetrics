# Installation

## Prerequisites

- Python 3.9 or newer
- `pip`
- Git
- Optional: Docker

The project has been verified locally with Python 3.9.6 in this workspace.

## Clone

```bash
cd MealMetrics
```

The repository remote URL could not be verified from this local workspace. After publishing on GitHub, clone the repository with its actual GitHub URL before running `cd MealMetrics`.

## Environment Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
```

On Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

## Dependencies

```bash
pip install -r requirements.txt
```

For test coverage tooling:

```bash
pip install -r requirements-dev.txt
```

## Configuration

No environment variables are required. The app automatically loads sample CSV files from `datasets/` when sample-data mode is enabled.

## Run

```bash
streamlit run app.py
```

Open `http://localhost:8501`.

## Run with Script

```bash
./scripts/run_dashboard.sh
```

This script assumes `.venv/` already exists and dependencies are installed.

## Docker

```bash
docker build -t mealmetrics .
docker run -p 8501:8501 mealmetrics
```

## Troubleshooting

| Symptom | Resolution |
| --- | --- |
| `ModuleNotFoundError: mealmetrics` | Run from the repository root with `streamlit run app.py`, or set `PYTHONPATH=src` for direct module commands. |
| App opens without data | Enable sample data in the sidebar or upload CSV files. |
| Time-series charts are empty | Confirm the CSV has a recognizable date column such as `Date` or `Order Date`. |
| Platform charts are empty | Confirm the CSV has `Platform` and delivery-time fields. |
| PDF export import error | Reinstall dependencies with `pip install -r requirements.txt`. |
