# Final Report

## Project Summary

MealMetrics is a Python and Streamlit analytics dashboard for personal food-delivery data. It transforms CSV order and delivery exports into interactive business-intelligence views, generated insights, and exportable reports.

## Objectives

- Convert notebook-based analysis into reusable software modules.
- Provide an upload-first user experience.
- Preserve useful spending, ordering, delivery, and statistical analysis.
- Demonstrate software engineering, data engineering, analytics, visualization, testing, and product thinking.

## Implementation

The project uses a source-layout Python package under `src/mealmetrics`. The dashboard reads uploaded or sample CSV files, normalizes schemas, cleans values, engineers features, applies sidebar filters, and renders Streamlit pages backed by Plotly charts.

## Architecture

The app has three main layers:

- Streamlit dashboard and UI components.
- Data processing and analytics modules.
- Report export helpers.

No separate backend service, database, external API, authentication, or persisted model artifact is implemented.

## Technologies

Python, Streamlit, Pandas, NumPy, Plotly, SciPy, Statsmodels, Scikit-Learn, OpenPyXL, ReportLab, Pytest, and Docker.

## Results

Using the bundled sample data, MealMetrics processes 80 order rows and 80 delivery rows. Verified sample metrics include total spending of `29710.0`, average order value of `371.375`, and average delivery time of `36.0` minutes.

## Testing Summary

The automated test suite verifies data cleaning, feature engineering, dataset splitting, monthly spending calculations, overview metrics, insights, and report generation.

## Challenges

- Supporting flexible CSV schema names without forcing a rigid upload template.
- Handling mixed date string formats from exported data.
- Separating notebook-style analysis into testable modules.
- Presenting meaningful insights without fabricating observations.

## Lessons Learned

Clean architecture makes analytics easier to test, reuse, and explain. Even simple forecasting and rule-based insights are more credible when the data pipeline is explicit and validated.

