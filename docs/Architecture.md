# Architecture

## High-Level Overview

MealMetrics is a local Streamlit analytics application. It accepts uploaded CSV files or sample datasets, processes them through a reusable analysis layer, and renders interactive analytics pages with Plotly.

```text
CSV Upload or Sample Dataset
        |
        v
Streamlit Sidebar Controls
        |
        v
Data Processing Layer
  - schema normalization
  - cleaning
  - feature engineering
  - dataset split
        |
        v
Analytics Layer
  - KPIs
  - summaries
  - rankings
  - distributions
  - outliers
  - insights
  - forecast
        |
        v
Dashboard Pages and Export Reports
```

## Component Breakdown

| Component | Location | Responsibility |
| --- | --- | --- |
| Root launcher | `app.py` | Adds `src/` to `sys.path` and launches Streamlit app. |
| Dashboard | `src/mealmetrics/dashboard/app.py` | Streamlit configuration, upload flow, filters, navigation, page renderers. |
| UI helpers | `src/mealmetrics/components/ui.py` | CSS theme, KPI cards, page headers, insight cards, dataframe sections. |
| Schema | `src/mealmetrics/analysis/schema.py` | Canonical column aliases, dataset profiling, validation helper. |
| Processing | `src/mealmetrics/analysis/processing.py` | CSV loading, cleaning, mixed-date parsing, feature engineering, data quality report. |
| Analytics | `src/mealmetrics/analysis/analytics.py` | KPIs, monthly/weekly/daily spend, summaries, rankings, outliers, correlations, trend analysis. |
| Insights | `src/mealmetrics/analysis/insights.py` | Rule-based insight generation from actual dataset statistics. |
| Forecasting | `src/mealmetrics/analysis/forecasting.py` | Lightweight linear regression monthly spend forecast. |
| Visualizations | `src/mealmetrics/analysis/visualizations.py` | Plotly chart builders and common chart styling. |
| Reports | `src/mealmetrics/analysis/reports.py` | Markdown, PDF, and Excel report generation. |
| Tests | `tests/` | Pytest coverage for processing, analytics, insights, and reports. |

## Request Flow

1. User opens the Streamlit app.
2. User uploads CSV files or enables sample data.
3. Streamlit caches file loading with `st.cache_data`.
4. Files are passed to `process_files`.
5. Cleaned data is split into order and delivery frames.
6. Sidebar filters are applied independently to order and delivery data.
7. The selected page calls analysis and visualization functions.
8. Reports are generated in-memory when the user clicks download buttons.

## Data Flow

The processing layer normalizes source columns into canonical names. Order-oriented datasets are recognized by fields such as `amount`, `date`, `cuisine`, or `payment_method`. Delivery-oriented datasets are recognized by `delivery_time_minutes` or `platform`.

Engineered fields include:

- `gross_spend`
- `tip_rate`
- `year`
- `month`
- `month_name`
- `month_period`
- `week`
- `weekday`
- `weekday_number`
- `day`
- `is_weekend`
- `day_type`
- `delivery_time_hours`
- `duplicate_record`

## Frontend

The frontend is a Streamlit application with a sidebar for navigation, uploads, sample-data mode, and filters. Plotly provides interactive charts. Custom CSS in `components/ui.py` implements the visual styling and KPI cards.

## Backend

There is no separate backend service. Python modules execute in-process inside the Streamlit runtime.

## Database

No database is implemented or required. Data exists in uploaded CSV buffers, bundled sample CSVs, Pandas DataFrames, and in-memory report bytes.

## APIs

No HTTP API endpoints are implemented. The only public programming interface is the internal Python module structure.

## Models

The only predictive model is a lightweight `LinearRegression` model from Scikit-Learn used by `forecast_monthly_spend`. It trains on monthly spend totals when at least three monthly periods exist. No trained model files are persisted.

## Design Decisions

- Use Streamlit for rapid deployment and portfolio-friendly interactivity.
- Keep notebook logic out of notebooks and inside reusable modules.
- Use schema aliases to tolerate common CSV export variations.
- Preserve duplicate order records while flagging duplicates for quality review.
- Use Plotly for professional interactive charts.
- Keep forecasting intentionally simple and transparent.
- Avoid external services so the app runs locally and in Docker.

## Scalability Considerations

The current design is suitable for personal CSV analytics and portfolio demos. For larger-scale use, future work could add chunked ingestion, persisted storage, background jobs, user accounts, and server-side report rendering.

