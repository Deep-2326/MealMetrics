from __future__ import annotations

from pathlib import Path
from typing import Iterable

import pandas as pd
import streamlit as st

from mealmetrics.analysis.analytics import (
    correlation_matrix,
    delivery_summary,
    detect_outliers_iqr,
    distribution_stats,
    group_summary,
    overview_metrics,
    restaurant_rankings,
    trend_analysis,
    weekday_weekend_comparison,
)
from mealmetrics.analysis.forecasting import forecast_monthly_spend
from mealmetrics.analysis.insights import generate_insights
from mealmetrics.analysis.processing import ProcessedData, clean_dataframe, process_files
from mealmetrics.analysis.reports import build_excel_report, build_markdown_report, build_pdf_report
from mealmetrics.analysis.visualizations import (
    box_or_violin,
    correlation_heatmap,
    daily_spending_chart,
    delivery_distribution_chart,
    monthly_spending_chart,
    platform_comparison_chart,
    spending_heatmap,
    top_dimension_chart,
    weekly_spending_chart,
)
from mealmetrics.components.ui import (
    dataframe_section,
    format_metric_value,
    inject_css,
    insight_cards,
    kpi_grid,
    page_title,
    render_hero_kpi_card,
)


ROOT = Path(__file__).resolve().parents[3]
EXAMPLE_FILES = [
    ROOT / "examples" / "food_order_history_5_months.csv",
    ROOT / "examples" / "delivery_time_data.csv",
]


st.set_page_config(
    page_title="MealMetrics — Enterprise Food Analytics",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)


@st.cache_data(show_spinner=False)
def load_example_data() -> ProcessedData:
    files = [str(path) for path in EXAMPLE_FILES if path.exists()]
    return process_files(files)


@st.cache_data(show_spinner=False)
def load_uploaded_data(file_payloads: list[tuple[str, bytes]]) -> ProcessedData:
    from io import BytesIO

    files = [BytesIO(payload) for _, payload in file_payloads]
    return process_files(files)


def main() -> None:
    # Inject Enterprise CSS Engine
    inject_css()

    # MealMetrics Official Vector Logo Header
    st.sidebar.markdown(
        """
        <div style="padding: 6px 0 20px 0; border-bottom: 1px solid #e3e8ef; margin-bottom: 24px;">
            <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 240 50" width="100%" height="46" fill="none">
              <defs>
                <linearGradient id="mm-grad-sb" x1="0%" y1="0%" x2="100%" y2="100%">
                  <stop offset="0%" stop-color="#673ab7"/>
                  <stop offset="100%" stop-color="#1e88e5"/>
                </linearGradient>
                <linearGradient id="mm-accent-sb" x1="0%" y1="100%" x2="100%" y2="0%">
                  <stop offset="0%" stop-color="#00c853"/>
                  <stop offset="100%" stop-color="#2196f3"/>
                </linearGradient>
              </defs>
              <rect x="2" y="4" width="42" height="42" rx="10" fill="url(#mm-grad-sb)" />
              <path d="M 13 25 A 12 12 0 1 1 33 25" stroke="#ffffff" stroke-width="2.5" stroke-linecap="round" fill="none" opacity="0.4"/>
              <rect x="15" y="23" width="3" height="9" rx="1.5" fill="#ffffff"/>
              <rect x="21" y="17" width="3" height="15" rx="1.5" fill="#ffffff"/>
              <rect x="27" y="13" width="3" height="19" rx="1.5" fill="url(#mm-accent-sb)"/>
              <circle cx="33" cy="13" r="2" fill="#ffffff"/>
              <text x="56" y="27" font-family="'Inter', 'Roboto', system-ui, sans-serif" font-size="20" font-weight="700" fill="#121926" letter-spacing="-0.02em">
                Meal<tspan fill="#5e35b1" font-weight="600">Metrics</tspan>
              </text>
              <text x="56" y="40" font-family="'Inter', 'Roboto', system-ui, sans-serif" font-size="8.5" font-weight="600" fill="#697586" letter-spacing="0.1em">
                ENTERPRISE FOOD ANALYTICS
              </text>
            </svg>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Sidebar Navigation Section Header
    st.sidebar.markdown('<p style="font-size: 0.8125rem; font-weight: 600; text-transform: uppercase; letter-spacing: 0.1em; color: #697586; margin-bottom: 12px;">Navigation</p>', unsafe_allow_html=True)

    page = st.sidebar.radio(
        "Navigate",
        [
            "Dashboard",
            "Overview",
            "Spending Analytics",
            "Restaurant Analytics",
            "Platform Analytics",
            "Delivery Analytics",
            "Ordering Behaviour",
            "Advanced Statistics",
            "Automated Insights",
            "Report Export",
            "Settings",
        ],
        label_visibility="collapsed",
    )

    # Sidebar Data Management Section
    st.sidebar.markdown('<p style="font-size: 0.8125rem; font-weight: 600; text-transform: uppercase; letter-spacing: 0.1em; color: #697586; margin-top: 28px; margin-bottom: 12px;">Data Management</p>', unsafe_allow_html=True)
    uploaded_files = st.sidebar.file_uploader("Upload Dataset CSV", type=["csv"], accept_multiple_files=True)
    use_examples = st.sidebar.toggle("Include Sample Data", value=not uploaded_files)

    if uploaded_files:
        payloads = [(file.name, file.getvalue()) for file in uploaded_files]
        data = load_uploaded_data(payloads)
    elif use_examples:
        data = load_example_data()
    else:
        data = ProcessedData(pd.DataFrame(), pd.DataFrame(), pd.DataFrame(), pd.DataFrame(), [])

    filtered = apply_sidebar_filters(data)

    if filtered.combined.empty:
        page_title("MealMetrics", "Upload a food order dataset or enable sample data to begin analysis.")
        return

    render_page(page, filtered)


def apply_sidebar_filters(data: ProcessedData) -> ProcessedData:
    combined = data.combined
    if combined.empty:
        return data

    st.sidebar.markdown('<p style="font-size: 0.8125rem; font-weight: 600; text-transform: uppercase; letter-spacing: 0.1em; color: #697586; margin-top: 28px; margin-bottom: 12px;">Filters</p>', unsafe_allow_html=True)

    filtered_orders = filter_frame(data.orders, "orders")
    filtered_delivery = filter_frame(data.delivery, "delivery")
    filtered_combined = pd.concat([filtered_orders, filtered_delivery], ignore_index=True, sort=False).drop_duplicates()
    return ProcessedData(filtered_orders, filtered_delivery, filtered_combined, data.quality, data.warnings)


def filter_frame(df: pd.DataFrame, key_prefix: str) -> pd.DataFrame:
    if df.empty:
        return df
    filtered = df.copy()

    if "date" in filtered.columns:
        min_date = filtered["date"].min().date()
        max_date = filtered["date"].max().date()
        date_range = st.sidebar.date_input(f"Date range ({key_prefix})", (min_date, max_date), key=f"{key_prefix}_date")
        if isinstance(date_range, tuple) and len(date_range) == 2:
            start, end = pd.to_datetime(date_range[0]), pd.to_datetime(date_range[1])
            filtered = filtered[(filtered["date"] >= start) & (filtered["date"] <= end)]

    for column in ["restaurant", "platform", "cuisine", "month_name", "weekday"]:
        if column in filtered.columns:
            values = sorted([str(value) for value in filtered[column].dropna().unique()])
            selection = st.sidebar.multiselect(column.replace("_", " ").title(), values, default=values, key=f"{key_prefix}_{column}")
            if selection:
                filtered = filtered[filtered[column].astype(str).isin(selection)]

    if "gross_spend" in filtered.columns:
        filtered = range_filter(filtered, "gross_spend", "Order amount", key_prefix)
    elif "amount" in filtered.columns:
        filtered = range_filter(filtered, "amount", "Order amount", key_prefix)

    if "delivery_time_minutes" in filtered.columns:
        filtered = range_filter(filtered, "delivery_time_minutes", "Delivery time", key_prefix)

    return filtered


def range_filter(df: pd.DataFrame, column: str, label: str, key_prefix: str) -> pd.DataFrame:
    series = df[column].dropna()
    if series.empty or float(series.min()) == float(series.max()):
        return df
    low, high = st.sidebar.slider(
        label,
        float(series.min()),
        float(series.max()),
        (float(series.min()), float(series.max())),
        key=f"{key_prefix}_{column}",
    )
    return df[(df[column] >= low) & (df[column] <= high)]


def render_page(page: str, data: ProcessedData) -> None:
    renderers = {
        "Dashboard": render_dashboard,
        "Overview": render_overview,
        "Spending Analytics": render_spending,
        "Restaurant Analytics": render_restaurants,
        "Platform Analytics": render_platforms,
        "Delivery Analytics": render_delivery,
        "Ordering Behaviour": render_behaviour,
        "Advanced Statistics": render_advanced,
        "Automated Insights": render_insights,
        "Report Export": render_export,
        "Settings": render_settings,
    }
    renderers[page](data)


def render_dashboard(data: ProcessedData) -> None:
    page_title("Dashboard", "Food Delivery Intelligence Overview")
    metrics = overview_metrics(data.orders, data.delivery)

    # Row 1: Hero KPI Cards
    kpi_grid(metrics)

    st.markdown('<div style="height: 16px;"></div>', unsafe_allow_html=True)

    # Row 2: Berry Two-Zone Composition (2/3 width main bar chart + 1/3 width platform share)
    col_left, col_right = st.columns([1.85, 1.15])
    with col_left:
        st.plotly_chart(monthly_spending_chart(data.orders), use_container_width=True)
    with col_right:
        st.plotly_chart(platform_comparison_chart(data.delivery), use_container_width=True)

    st.markdown('<div style="height: 20px;"></div>', unsafe_allow_html=True)

    # Row 3: Insights Section
    st.markdown('<h3 style="font-size: 1.35rem; font-weight: 600; color: #121926; margin-top: 24px; margin-bottom: 16px;">Automated Analytics Insights</h3>', unsafe_allow_html=True)
    insight_cards(generate_insights(data.orders, data.delivery, limit=5))


def render_overview(data: ProcessedData) -> None:
    page_title("Overview", "Executive Summary & Data Integrity")
    metrics = overview_metrics(data.orders, data.delivery)
    kpi_grid(metrics)
    st.divider()
    dataframe_section("Data Quality & Integrity Assessment", data.quality)


def render_spending(data: ProcessedData) -> None:
    page_title("Spending Analytics", "Time-Series Breakdown & Heatmap Analysis")

    left, right = st.columns(2)
    with left:
        st.plotly_chart(monthly_spending_chart(data.orders), use_container_width=True)
        st.plotly_chart(daily_spending_chart(data.orders), use_container_width=True)
    with right:
        st.plotly_chart(weekly_spending_chart(data.orders), use_container_width=True)
        st.plotly_chart(spending_heatmap(data.orders), use_container_width=True)

    spend_col = "gross_spend" if "gross_spend" in data.orders.columns else "amount"
    for column, title in [("platform", "Platform Spending Breakdown"), ("restaurant", "Restaurant Spending Breakdown"), ("cuisine", "Cuisine Spending Breakdown")]:
        if column in data.orders.columns and spend_col in data.orders.columns:
            st.plotly_chart(top_dimension_chart(data.orders, column, spend_col, title), use_container_width=True)


def render_restaurants(data: ProcessedData) -> None:
    page_title("Restaurant Analytics", "Performance Rankings & Speed Metrics")
    spend_col = "gross_spend" if "gross_spend" in data.orders.columns else "amount"
    if "restaurant" in data.orders.columns and spend_col in data.orders.columns:
        st.plotly_chart(top_dimension_chart(data.orders, "restaurant", spend_col, "Top Restaurant Rankings", top_n=15), use_container_width=True)
        dataframe_section("Detailed Restaurant Performance Comparison", restaurant_rankings(data.orders))
    elif "restaurant" in data.delivery.columns:
        st.plotly_chart(box_or_violin(data.delivery, "restaurant", "delivery_time_minutes", "Delivery Time by Restaurant"), use_container_width=True)
    else:
        st.warning("Restaurant fields were not detected.")


def render_platforms(data: ProcessedData) -> None:
    page_title("Platform Analytics", "Fulfillment Performance & Market Share")
    st.plotly_chart(platform_comparison_chart(data.delivery), use_container_width=True)
    if "platform" in data.delivery.columns and "delivery_time_minutes" in data.delivery.columns:
        summary = data.delivery.groupby("platform", as_index=False).agg(
            order_count=("delivery_time_minutes", "size"),
            average_delivery_time=("delivery_time_minutes", "mean"),
            median_delivery_time=("delivery_time_minutes", "median"),
            fastest_delivery=("delivery_time_minutes", "min"),
            slowest_delivery=("delivery_time_minutes", "max"),
        )
        summary["percentage_share"] = summary["order_count"] / summary["order_count"].sum()
        dataframe_section("Platform Performance Metrics", summary)
        st.plotly_chart(box_or_violin(data.delivery, "platform", "delivery_time_minutes", "Delivery Time Distribution by Platform", violin=True), use_container_width=True)
    else:
        st.warning("Platform delivery fields were not detected.")


def render_delivery(data: ProcessedData) -> None:
    page_title("Delivery Analytics", "Fulfillment Speed, Trends & Outliers")
    summary = delivery_summary(data.delivery)
    if summary:
        cols = st.columns(5)
        keys_labels = [
            ("average", "Average Speed", "purple"),
            ("median", "Median Speed", "blue"),
            ("fastest", "Fastest Delivery", "light"),
            ("slowest", "Slowest Delivery", "dark"),
            ("outlier_count", "Delivery Outliers", "light"),
        ]
        for col, (key, label, variant) in zip(cols, keys_labels):
            value = summary[key]
            formatted_val = f"{value:.1f} min" if key != "outlier_count" else str(value)
            with col:
                render_hero_kpi_card(label, formatted_val, variant=variant, icon="⏱️")

    st.plotly_chart(delivery_distribution_chart(data.delivery), use_container_width=True)
    if "time_of_day" in data.delivery.columns:
        st.plotly_chart(box_or_violin(data.delivery, "time_of_day", "delivery_time_minutes", "Delivery Time by Time of Day"), use_container_width=True)
    dataframe_section("Fulfillment Outlier Log (IQR Method)", detect_outliers_iqr(data.delivery, "delivery_time_minutes"))


def render_behaviour(data: ProcessedData) -> None:
    page_title("Ordering Behaviour", "Consumption Habits by Time, Day & Month")
    spend_col = "gross_spend" if "gross_spend" in data.orders.columns else "amount"
    source = data.orders if not data.orders.empty else data.delivery
    metric = spend_col if spend_col in source.columns else "delivery_time_minutes"

    col1, col2 = st.columns(2)
    for idx, (column, title) in enumerate([
        ("time_of_day", "Ordering Volume by Time of Day"),
        ("weekday", "Ordering Volume by Day of Week"),
        ("day_type", "Weekday vs Weekend Spending"),
        ("month_name", "Monthly Volume Trends"),
    ]):
        if column in source.columns and metric in source.columns:
            target_col = col1 if idx % 2 == 0 else col2
            with target_col:
                st.plotly_chart(top_dimension_chart(source, column, metric, title, top_n=12), use_container_width=True)


def render_advanced(data: ProcessedData) -> None:
    page_title("Advanced Statistics", "Correlation Matrix, Distribution & Forecast")
    combined = data.combined
    corr = correlation_matrix(combined)
    st.plotly_chart(correlation_heatmap(corr), use_container_width=True)

    numeric_columns = list(combined.select_dtypes(include="number").columns)
    if numeric_columns:
        selected = st.selectbox("Select Distribution Metric", numeric_columns)
        stats_row = distribution_stats(combined, selected)
        if stats_row:
            dataframe_section(f"Statistical Breakdown for {selected}", pd.DataFrame([stats_row]))
            st.plotly_chart(box_or_violin(combined.assign(metric_group="All"), "metric_group", selected, f"{selected} Density Distribution", violin=True), use_container_width=True)

    if not data.orders.empty:
        forecast = forecast_monthly_spend(data.orders)
        dataframe_section("Monthly Spend Predictive Forecast", forecast)
        spend_col = "gross_spend" if "gross_spend" in data.orders.columns else "amount"
        trend = trend_analysis(data.orders, spend_col)
        if trend:
            dataframe_section("Spend Trend Regression Metrics", pd.DataFrame([trend]))


def render_insights(data: ProcessedData) -> None:
    page_title("Automated Insights", "Pattern Recognition & Analytics Intelligence")
    insight_cards(generate_insights(data.orders, data.delivery, limit=12))


def render_export(data: ProcessedData) -> None:
    page_title("Report Export", "Download Executive Reports & Analytics Data")
    metrics = overview_metrics(data.orders, data.delivery)
    insights = generate_insights(data.orders, data.delivery, limit=12)

    st.markdown(
        """
        <div style="background-color: #ffffff; border: 1px solid #e3e8ef; border-radius: 10px; padding: 28px 32px; margin-bottom: 28px;">
            <h4 style="margin: 0 0 12px 0; color: #121926; font-size: 1.25rem;">Available Export Formats</h4>
            <p style="color: #697586; font-size: 0.95rem; margin-bottom: 24px;">Export fully compiled analytical reports, key summary metrics, and raw data frames in standard formats.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    col1, col2, col3 = st.columns(3)

    markdown = build_markdown_report(metrics, insights)
    with col1:
        st.download_button("📥 Download Markdown Report", markdown, file_name="mealmetrics_report.md", mime="text/markdown", use_container_width=True)

    pdf = build_pdf_report(metrics, insights)
    with col2:
        st.download_button("📥 Download PDF Executive Report", pdf, file_name="mealmetrics_report.pdf", mime="application/pdf", use_container_width=True)

    excel = build_excel_report(metrics, insights, data.quality, data.orders, data.delivery)
    with col3:
        st.download_button(
            "📥 Download Excel Data Workbook",
            excel,
            file_name="mealmetrics_report.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True,
        )

    st.divider()
    st.markdown('<h4 style="font-size: 1.25rem; color: #121926; font-weight: 600;">Executive Report Preview</h4>', unsafe_allow_html=True)
    st.markdown(markdown)


def render_settings(data: ProcessedData) -> None:
    page_title("Settings", "Schema Configuration & Raw Data Inspector")
    st.markdown('<h4 style="font-size: 1.15rem; color: #121926; font-weight: 600; margin-bottom: 16px;">Active Dataset Columns</h4>', unsafe_allow_html=True)
    cols = [column for column in data.combined.columns]
    st.markdown("".join(f'<span class="berry-chip">{column}</span>' for column in cols), unsafe_allow_html=True)

    if data.warnings:
        st.markdown('<h4 style="font-size: 1.15rem; color: #121926; font-weight: 600; margin-top: 24px; margin-bottom: 14px;">Validation Warnings</h4>', unsafe_allow_html=True)
        for warning in data.warnings:
            st.warning(warning)

    dataframe_section("Processed Data Inspector (Top 100 Rows)", data.combined.head(100))


if __name__ == "__main__":
    main()
