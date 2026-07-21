# API Documentation

MealMetrics does not implement external HTTP API endpoints.

The application is a Streamlit app that runs local Python code in-process. Its internal module APIs are documented below for maintainers and interview discussion.

## Processing API

### `read_csv_file(file)`

Reads a CSV file path or binary file-like object into a Pandas DataFrame.

### `clean_dataframe(raw_df)`

Normalizes column names, removes fully empty rows, flags duplicate records, coerces numeric fields, parses mixed-format dates, converts delivery time units, clips negative numeric values, and engineers features.

### `process_files(files)`

Processes one or more CSV files and returns a `ProcessedData` dataclass containing:

- `orders`
- `delivery`
- `combined`
- `quality`
- `warnings`

## Analytics API

### `overview_metrics(orders, delivery)`

Returns dashboard KPI values such as total orders, total spending, average order value, average delivery time, favorite restaurant, favorite platform, and monthly extremes.

### `monthly_spending(df, spend_col="gross_spend")`

Returns monthly spend, order count, average order value, percentage growth, and rolling average.

### `restaurant_rankings(orders)`

Returns restaurant order counts, spend totals, averages, share, rank, and value score.

### `delivery_summary(delivery)`

Returns average, median, fastest, slowest, standard deviation, and z-score outlier count for delivery time.

### `detect_outliers_iqr(df, column)`

Returns rows outside 1.5 IQR bounds.

### `trend_analysis(df, value_col)`

Uses Statsmodels OLS regression over order sequence to calculate slope, p-value, and R-squared.

## Report API

### `build_markdown_report(metrics, insights)`

Returns a Markdown string.

### `build_pdf_report(metrics, insights)`

Returns PDF bytes generated with ReportLab.

### `build_excel_report(metrics, insights, quality, orders, delivery)`

Returns Excel workbook bytes generated with OpenPyXL through Pandas.

## Errors

Most internal functions return empty DataFrames or empty dictionaries when required columns are unavailable. CSV parsing errors from Pandas are not wrapped by a custom exception layer.

