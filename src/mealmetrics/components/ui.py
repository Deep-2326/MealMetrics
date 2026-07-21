from __future__ import annotations

from typing import Iterable, Sequence
import pandas as pd
import streamlit as st


def inject_css() -> None:
    """Injects the enhanced Enterprise Berry Design System CSS engine into Streamlit's root DOM."""
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Roboto:wght@400;500;600;700&display=swap');

        /* ==========================================================================
           1. ENTERPRISE BERRY DESIGN SYSTEM TOKENS & SCALES
           ========================================================================== */
        :root {
            /* Primary Palette (Blue) */
            --palette-primary-light: #e3f2fd;
            --palette-primary-200: #90caf9;
            --palette-primary-main: #2196f3;
            --palette-primary-dark: #1e88e5;
            --palette-primary-800: #1565c0;

            /* Secondary Palette (Deep Purple) */
            --palette-secondary-light: #ede7f6;
            --palette-secondary-200: #b39ddb;
            --palette-secondary-main: #673ab7;
            --palette-secondary-dark: #5e35b1;
            --palette-secondary-800: #4527a0;

            /* Neutral / Grey Scale */
            --palette-grey-50: #f8fafc;
            --palette-grey-100: #eef2f6; /* Main canvas background */
            --palette-grey-200: #e3e8ef; /* Borders & dividers */
            --palette-grey-300: #cdd5df;
            --palette-grey-500: #697586; /* Captions & secondary text */
            --palette-grey-600: #4b5565;
            --palette-grey-700: #364152; /* Primary body text */
            --palette-grey-900: #121926; /* Headings & main text */

            /* Semantic Colors */
            --palette-success-light: #b9f6ca;
            --palette-success-main: #00e676;
            --palette-success-dark: #00c853;

            --palette-error-light: #ef9a9a;
            --palette-error-main: #f44336;
            --palette-error-dark: #c62828;

            --palette-warning-light: #fff8e1;
            --palette-warning-main: #ffe57f;
            --palette-warning-dark: #ffc107;

            --palette-orange-light: #fbe9e7;
            --palette-orange-main: #ffab91;
            --palette-orange-dark: #d84315;

            /* Surface & Geometry */
            --border-radius: 10px;
            --spacing-grid: 28px;
            --font-family: 'Inter', 'Roboto', -apple-system, BlinkMacSystemFont, sans-serif;
            --shadow-hover: 0 4px 20px 0 rgba(32, 40, 45, 0.08);
        }

        /* ==========================================================================
           2. GLOBAL STREAMLIT APP ENGINE & TYPOGRAPHY OVERRIDES
           ========================================================================== */
        .stApp {
            background-color: var(--palette-grey-100) !important;
            font-family: var(--font-family) !important;
            color: var(--palette-grey-700) !important;
            font-size: 0.95rem !important;
        }

        .block-container {
            padding-top: 1.75rem !important;
            padding-bottom: 3.5rem !important;
            padding-left: 2.5rem !important;
            padding-right: 2.5rem !important;
            max-width: 1600px !important;
        }

        /* Enterprise Typography Hierarchy (+20% scale for visual impact) */
        h1, h2, h3, h4, h5, h6 {
            font-family: var(--font-family) !important;
            color: var(--palette-grey-900) !important;
            letter-spacing: -0.02em !important;
            margin-top: 0 !important;
        }

        h1 { font-size: 2.5rem !important; font-weight: 700 !important; line-height: 1.2 !important; }
        h2 { font-size: 1.75rem !important; font-weight: 700 !important; line-height: 1.3 !important; }
        h3 { font-size: 1.35rem !important; font-weight: 600 !important; line-height: 1.35 !important; }
        h4 { font-size: 1.15rem !important; font-weight: 600 !important; line-height: 1.4 !important; }
        h5 { font-size: 1rem !important; font-weight: 600 !important; line-height: 1.5 !important; }
        h6 { font-size: 0.875rem !important; font-weight: 600 !important; line-height: 1.5 !important; }

        p, label, span, div {
            font-family: var(--font-family);
        }

        /* Streamlit Dividers */
        hr {
            margin: 2rem 0 !important;
            border: 0 !important;
            border-top: 1px solid var(--palette-grey-200) !important;
        }

        /* ==========================================================================
           3. BERRY SIDEBAR & NAVIGATION STYLING
           ========================================================================== */
        section[data-testid="stSidebar"] {
            background-color: #ffffff !important;
            border-right: 1px solid var(--palette-grey-200) !important;
            box-shadow: none !important;
            min-width: 280px !important;
        }

        section[data-testid="stSidebar"] .block-container {
            padding: 1.75rem 1.25rem !important;
        }

        /* Sidebar Navigation Items */
        section[data-testid="stSidebar"] div[aria-label="Navigate"] div[role="radiogroup"] {
            gap: 6px !important;
        }

        section[data-testid="stSidebar"] div[aria-label="Navigate"] label[data-baseweb="radio"] {
            background-color: transparent;
            border-radius: var(--border-radius) !important;
            padding: 12px 16px !important;
            margin-bottom: 2px !important;
            transition: all 0.2s ease-in-out !important;
            cursor: pointer !important;
            width: 100% !important;
            border: 1px solid transparent;
        }

        section[data-testid="stSidebar"] div[aria-label="Navigate"] label[data-baseweb="radio"]:hover {
            background-color: var(--palette-secondary-light) !important;
            color: var(--palette-secondary-dark) !important;
        }

        section[data-testid="stSidebar"] div[aria-label="Navigate"] label[data-baseweb="radio"]:has(input:checked) {
            background-color: var(--palette-secondary-light) !important;
            border-color: rgba(103, 58, 183, 0.2) !important;
        }

        section[data-testid="stSidebar"] div[aria-label="Navigate"] label[data-baseweb="radio"] p {
            color: var(--palette-grey-700) !important;
            font-size: 1rem !important;
            font-weight: 500 !important;
            margin: 0 !important;
        }

        section[data-testid="stSidebar"] div[aria-label="Navigate"] label[data-baseweb="radio"]:has(input:checked) p {
            color: var(--palette-secondary-dark) !important;
            font-weight: 600 !important;
        }

        /* Sidebar Section Labels */
        section[data-testid="stSidebar"] p {
            font-size: 0.8125rem !important;
            font-weight: 600 !important;
            text-transform: uppercase !important;
            letter-spacing: 0.1em !important;
            color: var(--palette-grey-500) !important;
        }

        /* Hide radio circle default widget dots for cleaner menu list */
        section[data-testid="stSidebar"] div[aria-label="Navigate"] div[data-testid="stMarkdownContainer"] ~ div {
            display: none !important;
        }

        /* ==========================================================================
           4. BERRY ENTERPRISE CARD COMPONENTS
           ========================================================================== */
        /* Universal MainCard Container */
        .berry-main-card {
            background-color: #ffffff;
            border: 1px solid var(--palette-grey-200);
            border-radius: var(--border-radius);
            padding: 28px 32px;
            margin-bottom: 28px;
            transition: box-shadow 0.25s ease-in-out;
            position: relative;
        }

        .berry-main-card:hover {
            box-shadow: var(--shadow-hover);
        }

        .berry-card-header {
            display: flex;
            align-items: center;
            justify-content: space-between;
            margin-bottom: 20px;
            padding-bottom: 16px;
            border-bottom: 1px solid var(--palette-grey-200);
        }

        .berry-card-title {
            font-size: 1.3rem;
            font-weight: 600;
            color: var(--palette-grey-900);
            margin: 0;
        }

        .berry-card-subtitle {
            font-size: 0.875rem;
            color: var(--palette-grey-500);
            margin-top: 4px;
        }

        /* Hero KPI Card Pattern with 210px Circle Overlays */
        .berry-kpi-card {
            position: relative;
            overflow: hidden;
            border-radius: var(--border-radius);
            padding: 28px;
            margin-bottom: 24px;
            min-height: 165px;
            display: flex;
            flex-direction: column;
            justify-content: space-between;
            box-shadow: none;
            transition: transform 0.2s ease, box-shadow 0.2s ease;
        }

        .berry-kpi-card:hover {
            box-shadow: var(--shadow-hover);
            transform: translateY(-2px);
        }

        /* 210px Decorative Circle Overlays */
        .berry-kpi-card::before {
            content: "";
            position: absolute;
            width: 220px;
            height: 220px;
            border-radius: 50%;
            top: -125px;
            right: -15px;
            opacity: 0.45;
            pointer-events: none;
        }

        .berry-kpi-card::after {
            content: "";
            position: absolute;
            width: 220px;
            height: 220px;
            border-radius: 50%;
            top: -85px;
            right: -95px;
            opacity: 0.45;
            pointer-events: none;
        }

        /* Hero KPI Color Variants */
        .berry-kpi-purple {
            background-color: var(--palette-secondary-dark);
            color: #ffffff;
        }
        .berry-kpi-purple::before, .berry-kpi-purple::after {
            background-color: var(--palette-secondary-800);
        }

        .berry-kpi-blue {
            background-color: var(--palette-primary-dark);
            color: #ffffff;
        }
        .berry-kpi-blue::before, .berry-kpi-blue::after {
            background-color: var(--palette-primary-800);
        }

        .berry-kpi-dark {
            background-color: var(--palette-grey-900);
            color: #ffffff;
        }
        .berry-kpi-dark::before, .berry-kpi-dark::after {
            background-color: #29314f;
        }

        .berry-kpi-light {
            background-color: #ffffff;
            border: 1px solid var(--palette-grey-200);
            color: var(--palette-grey-900);
        }
        .berry-kpi-light::before, .berry-kpi-light::after {
            background-color: var(--palette-grey-100);
        }

        /* KPI Card Typography */
        .berry-kpi-value {
            font-size: 2.5rem;
            font-weight: 700;
            line-height: 1.1;
            margin: 14px 0 8px 0;
            letter-spacing: -0.03em;
        }

        .berry-kpi-label {
            font-size: 1.05rem;
            font-weight: 600;
            opacity: 0.95;
        }

        .berry-kpi-header {
            display: flex;
            align-items: center;
            justify-content: space-between;
        }

        .berry-kpi-icon-box {
            width: 48px;
            height: 48px;
            border-radius: var(--border-radius);
            display: flex;
            align-items: center;
            justify-content: center;
            background: rgba(255, 255, 255, 0.2);
            font-size: 1.4rem;
        }

        .berry-kpi-light .berry-kpi-icon-box {
            background: var(--palette-secondary-light);
            color: var(--palette-secondary-dark);
        }

        /* Trend Badge */
        .berry-trend-badge {
            display: inline-flex;
            align-items: center;
            gap: 6px;
            padding: 6px 12px;
            border-radius: 8px;
            font-size: 0.85rem;
            font-weight: 600;
        }

        .berry-trend-up {
            background-color: var(--palette-success-light);
            color: var(--palette-success-dark);
        }

        .berry-trend-down {
            background-color: var(--palette-orange-light);
            color: var(--palette-orange-dark);
        }

        /* ==========================================================================
           5. ENTERPRISE TABLES, INPUTS & FORM CONTROLS OVERRIDES
           ========================================================================== */
        /* Streamlit Native Metric Override */
        div[data-testid="stMetric"] {
            background-color: #ffffff !important;
            border: 1px solid var(--palette-grey-200) !important;
            border-radius: var(--border-radius) !important;
            padding: 24px 28px !important;
            box-shadow: none !important;
            transition: box-shadow 0.2s ease-in-out !important;
        }

        div[data-testid="stMetric"]:hover {
            box-shadow: var(--shadow-hover) !important;
        }

        div[data-testid="stMetricLabel"] p {
            color: var(--palette-grey-500) !important;
            font-size: 1rem !important;
            font-weight: 600 !important;
        }

        div[data-testid="stMetricValue"] div {
            color: var(--palette-grey-900) !important;
            font-size: 2.25rem !important;
            font-weight: 700 !important;
        }

        /* Buttons — Distinctive Berry Capitalize Text Transform */
        .stButton button, .stDownloadButton button {
            text-transform: capitalize !important;
            font-family: var(--font-family) !important;
            font-weight: 600 !important;
            font-size: 0.95rem !important;
            border-radius: var(--border-radius) !important;
            padding: 10px 24px !important;
            background-color: var(--palette-primary-main) !important;
            color: #ffffff !important;
            border: none !important;
            box-shadow: none !important;
            transition: all 0.2s ease-in-out !important;
        }

        .stButton button:hover, .stDownloadButton button:hover {
            background-color: var(--palette-primary-dark) !important;
            transform: translateY(-1px) !important;
            box-shadow: 0 4px 14px rgba(33, 150, 243, 0.25) !important;
        }

        /* Form Inputs (OutlinedInput Style) */
        div[data-baseweb="select"] > div,
        div[data-baseweb="input"] input,
        .stMultiSelect div[data-baseweb="select"] {
            background-color: var(--palette-grey-50) !important;
            border-radius: var(--border-radius) !important;
            border-color: var(--palette-grey-300) !important;
            font-size: 0.95rem !important;
            font-weight: 500 !important;
            color: var(--palette-grey-900) !important;
            padding: 4px 8px !important;
        }

        div[data-baseweb="select"] > div:hover,
        div[data-baseweb="input"]:hover {
            border-color: var(--palette-primary-200) !important;
        }

        /* Enterprise DataGrid & Tables Override */
        div[data-testid="stDataFrame"] {
            border: 1px solid var(--palette-grey-200) !important;
            border-radius: var(--border-radius) !important;
            overflow: hidden !important;
            background-color: #ffffff !important;
            margin-top: 12px !important;
            margin-bottom: 24px !important;
        }

        div[data-testid="stDataFrame"] th {
            background-color: var(--palette-grey-50) !important;
            color: var(--palette-grey-600) !important;
            font-weight: 600 !important;
            font-size: 0.95rem !important;
            border-bottom: 1px solid var(--palette-grey-200) !important;
            padding: 16px 20px !important;
        }

        div[data-testid="stDataFrame"] td {
            font-size: 0.95rem !important;
            color: var(--palette-grey-900) !important;
            padding: 14px 20px !important;
        }

        /* Breadcrumb Navigation Bar */
        .berry-breadcrumb {
            display: flex;
            align-items: center;
            gap: 10px;
            font-size: 0.95rem;
            color: var(--palette-grey-500);
            margin-bottom: 12px;
            font-weight: 500;
        }

        .berry-breadcrumb a {
            color: var(--palette-secondary-dark);
            text-decoration: none;
            font-weight: 600;
        }

        .berry-breadcrumb span.separator {
            color: var(--palette-grey-300);
        }

        .berry-chip {
            display: inline-flex;
            align-items: center;
            border: 1px solid var(--palette-grey-200);
            border-radius: 27px;
            padding: 6px 16px;
            margin: 0 8px 8px 0;
            font-size: 0.875rem;
            font-weight: 500;
            color: var(--palette-grey-700);
            background: var(--palette-grey-50);
        }

        /* List Items for Popular Card / Data Lists */
        .berry-list-item {
            display: flex;
            align-items: center;
            justify-content: space-between;
            padding: 14px 0;
            border-bottom: 1px solid var(--palette-grey-200);
        }

        .berry-list-item:last-child {
            border-bottom: none;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def page_title(title: str, subtitle: str | None = None) -> None:
    """Renders page header with prominent title, subtitle, and breadcrumbs."""
    st.markdown(
        f"""
        <div style="margin-bottom: 32px; border-bottom: 1px solid #e3e8ef; padding-bottom: 20px;">
            <div class="berry-breadcrumb">
                <span>Home</span> <span class="separator">/</span> <span>{title}</span>
            </div>
            <h1 style="margin: 0; font-size: 2.5rem; color: #121926; font-weight: 700; letter-spacing: -0.02em;">{title}</h1>
            {f'<p style="margin: 8px 0 0 0; color: #697586; font-size: 1.05rem; font-weight: 400;">{subtitle}</p>' if subtitle else ''}
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_hero_kpi_card(
    title: str,
    value: str,
    variant: str = "purple",
    icon: str = "📊",
    trend_text: str | None = None,
    trend_up: bool = True,
) -> None:
    """Renders Berry Hero KPI card with prominent typography and 220px decorative circle overlays."""
    variant_class = f"berry-kpi-{variant}"
    trend_html = ""
    if trend_text:
        trend_class = "berry-trend-up" if trend_up else "berry-trend-down"
        arrow = "↑" if trend_up else "↓"
        trend_html = f'<span class="berry-trend-badge {trend_class}">{arrow} {trend_text}</span>'

    st.markdown(
        f"""
        <div class="berry-kpi-card {variant_class}">
            <div class="berry-kpi-header">
                <span class="berry-kpi-label">{title}</span>
                <div class="berry-kpi-icon-box">{icon}</div>
            </div>
            <div class="berry-kpi-value">{value}</div>
            <div style="display: flex; align-items: center; justify-content: space-between;">
                {trend_html}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def kpi_grid(metrics: dict[str, object], currency_symbol: str = "₹") -> None:
    """Renders the top summary KPI row using Berry Hero & Compact card patterns."""
    cols = st.columns(4)

    # 1. Total Spending (Hero Purple)
    with cols[0]:
        val = format_metric_value("total_spending", metrics.get("total_spending"), currency_symbol)
        render_hero_kpi_card("Total Spending", val, variant="purple", icon="💳", trend_text="Active Period", trend_up=True)

    # 2. Total Orders (Hero Blue)
    with cols[1]:
        val = format_metric_value("total_orders", metrics.get("total_orders"), currency_symbol)
        render_hero_kpi_card("Total Orders", val, variant="blue", icon="🛍️", trend_text="Logged", trend_up=True)

    # 3. Average Order Value (Hero Light/White)
    with cols[2]:
        val = format_metric_value("average_order_value", metrics.get("average_order_value"), currency_symbol)
        render_hero_kpi_card("Avg Order Value", val, variant="light", icon="🍔", trend_text="Per Order", trend_up=True)

    # 4. Avg Delivery Time (Hero Dark)
    with cols[3]:
        val = format_metric_value("average_delivery_time", metrics.get("average_delivery_time"), currency_symbol)
        render_hero_kpi_card("Avg Delivery Time", val, variant="dark", icon="⏱️", trend_text="Minutes", trend_up=False)


def format_metric_value(key: str, value: object, currency_symbol: str) -> str:
    """Formats numeric metric values cleanly."""
    if value is None:
        return "Unavailable"
    if key in {"total_spending", "average_order_value", "most_expensive_order", "cheapest_order", "average_monthly_spend"}:
        return f"{currency_symbol}{float(value):,.0f}"
    if key == "average_delivery_time":
        return f"{float(value):.1f} min" if float(value or 0) else "Unavailable"
    if isinstance(value, float):
        return f"{value:,.1f}"
    return str(value)


def insight_cards(insights: Iterable[str]) -> None:
    """Renders AI insight cards styled in Berry alert containers with enterprise typography."""
    for insight in insights:
        st.markdown(
            f"""
            <div style="background-color: #ffffff; border: 1px solid #e3e8ef; border-left: 4px solid #5e35b1; border-radius: 10px; padding: 18px 22px; margin-bottom: 16px; font-size: 1rem; line-height: 1.5; color: #364152; box-shadow: 0 2px 6px rgba(0,0,0,0.03);">
                <div style="display: flex; align-items: flex-start; gap: 12px;">
                    <span style="font-size: 1.25rem; color: #5e35b1;">💡</span>
                    <div style="font-weight: 500;">{insight}</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )


def dataframe_section(title: str, df: pd.DataFrame) -> None:
    """Renders table section with prominent headers and enterprise padding."""
    st.markdown(
        f"""
        <div style="margin-top: 28px; margin-bottom: 12px;">
            <h4 style="margin: 0; font-size: 1.25rem; font-weight: 600; color: #121926;">{title}</h4>
        </div>
        """,
        unsafe_allow_html=True,
    )
    if df.empty:
        st.warning("No matching data available.")
    else:
        st.dataframe(df, use_container_width=True, hide_index=True)
