# Test Report

## Scope

This report summarizes the automated verification performed for MealMetrics during repository standardization.

## Test Methodology

The project uses Pytest. Tests focus on reusable application logic rather than Streamlit browser interactions.

Verified areas:

- CSV cleaning and schema normalization
- Mixed-format date parsing
- Duplicate-record flagging
- Feature engineering
- Order and delivery dataset splitting
- Monthly spending calculations
- Overview metrics
- Dataset-backed insight generation
- Forecasting and trend analysis
- Markdown, PDF, and Excel report generation
- Python syntax compilation for app and package modules

## Environment

| Item | Value |
| --- | --- |
| Operating system | macOS / Darwin |
| Python | 3.9.6 |
| Streamlit | 1.50.0 |
| Pandas | 2.3.3 |
| NumPy | 2.0.2 |
| Plotly | 6.9.0 |
| Scikit-Learn | 1.6.1 |
| SciPy | 1.13.1 |
| Statsmodels | 0.14.6 |
| OpenPyXL | 3.1.5 |
| ReportLab | 5.0.0 |
| Pytest | 8.4.2 |
| Pytest-Cov | 7.1.0 |
| Docker CLI | Not installed in this environment |

## Commands Executed

```bash
python -m py_compile app.py src/mealmetrics/dashboard/app.py src/mealmetrics/analysis/*.py src/mealmetrics/components/*.py
pytest --cov=mealmetrics --cov-report=term-missing --cov-report=xml --durations=10
```

Docker build execution was not performed because the `docker` command is not installed in this environment.

## Test Summary

| Metric | Result |
| --- | --- |
| Passed tests | 7 |
| Failed tests | 0 |
| Skipped tests | 0 |
| Execution time | 2.06 seconds |
| Overall coverage | 41% |
| Coverage artifact | `coverage.xml` |

## Test Cases

| Test | Purpose | Result |
| --- | --- | --- |
| `test_clean_dataframe_normalizes_columns_and_engineers_features` | Validates column normalization, numeric coercion, gross spend, month period, and weekday/weekend engineering. | Passed |
| `test_process_files_splits_order_and_delivery_frames` | Confirms multiple CSVs are split into order and delivery frames. | Passed |
| `test_clean_dataframe_handles_mixed_date_formats_and_flags_duplicates` | Confirms mixed date strings are parsed and duplicate records are flagged without dropping legitimate orders. | Passed |
| `test_monthly_spending_adds_growth_and_rolling_average` | Confirms monthly spend totals, growth rates, and rolling average. | Passed |
| `test_overview_and_insights_are_dataset_backed` | Confirms KPI and insight generation from provided DataFrames. | Passed |
| `test_forecast_and_trend_analysis_return_numeric_results` | Confirms forecasting and Statsmodels trend output. | Passed |
| `test_reports_are_generated` | Confirms Markdown, PDF, and Excel report builders return valid outputs. | Passed |

## Coverage Summary

```text
TOTAL 744 statements, 439 missed, 41% coverage
```

Modules with low or zero coverage are primarily Streamlit page renderers, CSS/UI helper rendering, and Plotly visualization builders. These are not currently browser-tested. Future test work should add Streamlit app testing, snapshot tests for chart figure structures, and smoke tests for each dashboard page.

## Screenshots

Dashboard screenshot:

![Dashboard](../assets/screenshots/dashboard.png)

## Conclusion

The automated tests pass and cover the core data processing, analytics, forecasting, insight, and export logic. Coverage is acceptable for the current release documentation but should be expanded before treating this as a production service.
