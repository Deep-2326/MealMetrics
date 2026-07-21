# MealMetrics

**Enterprise Food Delivery Intelligence & Analytics Dashboard**

MealMetrics is a professional Streamlit analytics application that transforms personal food-delivery CSV exports into an interactive business-intelligence dashboard. Built around the Berry Design System architecture, it validates uploaded data, normalizes common schemas, engineers spending and delivery metrics, generates Plotly visualizations, produces dataset-backed insights, and exports executive reports.

![MealMetrics logo](assets/logo/logo.svg)

## Running Locally

🚀 **Launch the Application Locally:**

```bash
git clone https://github.com/Deep-2326/MealMetrics.git
cd MealMetrics
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

Then open `http://localhost:8501` in your browser.

---

## Motivation

Food delivery history is usually trapped in unorganized spreadsheets or app exports. MealMetrics reframes that raw data as a professional enterprise analytics product: spending trends, restaurant behavior, platform performance, delivery reliability, ordering habits, statistical analysis, and exportable reports are available from a single upload-first interface.

## Problem Statement

Notebook-based data analysis is useful for initial exploration, but it is hard to reuse, test, deploy, or present as production software engineering work. MealMetrics converts exploratory notebook code into a modular Python package with a Streamlit frontend, reusable analysis modules, automated Pytest suites, sample datasets, architecture documentation, and report generation.

## Key Features

- **Upload & Dataset Support**: Upload one or more CSV files from food delivery exports or use bundled sample datasets from `datasets/` for immediate exploration.
- **Schema Normalization**: Normalize common column names such as `Date`, `Amount`, `Category`, `Time_of_Day`, `Delivery Time (mins)`, and `Platform`.
- **Data Cleaning & Pipeline**: Clean missing rows, coerce numeric fields, parse mixed date formats, clip negative values, and flag duplicate records automatically.
- **Feature Engineering**: Compute `gross_spend`, `tip_rate`, calendar dimensions, weekday/weekend flags, and delivery speed metrics.
- **Interactive Analytics Pages**: 11 pages covering Dashboard, Overview, Spending Analytics, Restaurant Analytics, Platform Analytics, Delivery Analytics, Ordering Behaviour, Advanced Statistics, Automated Insights, Report Export, and Settings.
- **Plotly Visualizations**: Interactive charts with hover tooltips, zoom controls, series filtering, and built-in image export.
- **Automated Insights & Statistics**: Generate dataset-backed personal insights, linear spend forecasts, IQR outlier logs, correlation matrix heatmaps, and Statsmodels trend metrics.
- **Multi-Format Report Export**: Export executive reports directly into Markdown, PDF, and Excel workbook formats.
- **Automated Testing**: Fully covered by Pytest suites for data processing, analytics, insight generation, and report export.

## Screenshots

![MealMetrics Dashboard](assets/screenshots/dashboard.png)

*Additional visual assets and architecture diagrams are stored in `assets/logo/` and `assets/diagrams/`.*

## Architecture Overview

MealMetrics follows a source-layout Python package architecture under `src/mealmetrics`:

- `src/mealmetrics/dashboard/`: Streamlit entrypoint (`app.py`) and page renderers.
- `src/mealmetrics/components/`: Reusable Berry Design System UI primitives and CSS engine (`ui.py`).
- `src/mealmetrics/analysis/`: Schema normalization, cleaning, feature engineering, statistical models, insights, forecasting, Plotly charts (`visualizations.py`), and report generators.
- `datasets/`: Bundled sample CSV datasets for immediate application exploration.
- `tests/`: Pytest unit and integration test suites.

```text
MealMetrics/
├── README.md
├── LICENSE
├── .gitignore
├── Dockerfile
├── app.py
├── pyproject.toml
├── requirements.txt
├── requirements-dev.txt
├── assets/
│   ├── diagrams/
│   ├── logo/
│   └── screenshots/
├── datasets/
├── docs/
├── reports/
├── scripts/
├── src/
│   └── mealmetrics/
│       ├── analysis/
│       ├── components/
│       └── dashboard/
└── tests/
```

## Technology Stack

- **Core**: Python 3.10+
- **Frontend / Dashboard**: Streamlit
- **Data Processing**: Pandas, NumPy
- **Visualizations**: Plotly Express, Plotly Graph Objects
- **Statistics & Forecasting**: SciPy, Statsmodels, Scikit-Learn
- **Report Generation**: OpenPyXL (Excel), ReportLab (PDF)
- **Testing**: Pytest
- **Containerization**: Docker

## Installation & Setup

```bash
# Clone repository
git clone https://github.com/Deep-2326/MealMetrics.git
cd MealMetrics

# Create virtual environment
python3 -m venv .venv
source .venv/bin/activate

# Install production dependencies
pip install -r requirements.txt

# Install development & test dependencies (optional)
pip install -r requirements-dev.txt
```

## Usage

```bash
streamlit run app.py
```

Open `http://localhost:8501` in your browser. Enable **Include Sample Data** in the sidebar or upload your own food delivery CSV exports.

## Running Tests

```bash
pytest
```

## Docker Deployment

```bash
# Build container image
docker build -t mealmetrics .

# Run container
docker run -p 8501:8501 mealmetrics
```

Access the application at `http://localhost:8501`.

## Sample Results

Using the bundled dataset, the processing pipeline analyzes 80 order records and 80 delivery records. Verified overview metrics include total spending of `₹29,710`, average order value of `₹371.38`, average delivery time of `36.0 minutes`, and Momo Momo as the highest-spend restaurant.

## Limitations

- Data processing depends on CSV column availability; dashboard pages degrade gracefully when required fields are missing.
- Spend forecasting uses linear regression models intended for directional insight rather than financial advice.
- Operates entirely client-side/in-memory on uploaded datasets with zero persistent external server state or database requirements.

## License

Distributed under the MIT License. See [LICENSE](LICENSE) for more details.
