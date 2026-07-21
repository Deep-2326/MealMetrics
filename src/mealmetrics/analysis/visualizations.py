from __future__ import annotations

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from mealmetrics.analysis.analytics import daily_spending, group_summary, monthly_spending, weekly_spending

# Berry Design System Official Palette Tokens
BERRY_PRIMARY = "#2196f3"      # primary.main
BERRY_PRIMARY_DARK = "#1e88e5" # primary.dark
BERRY_SECONDARY = "#673ab7"    # secondary.main
BERRY_SECONDARY_DARK = "#5e35b1"# secondary.dark
BERRY_PRIMARY_200 = "#90caf9"   # primary.200
BERRY_SECONDARY_200 = "#b39ddb" # secondary.200
BERRY_SUCCESS = "#00c853"       # success.dark
BERRY_ORANGE = "#d84315"        # orange.dark
BERRY_GREY_200 = "#e3e8ef"      # grey.200
BERRY_GREY_500 = "#697586"      # grey.500
BERRY_GREY_700 = "#364152"      # grey.700
BERRY_GREY_900 = "#121926"      # grey.900

COLORWAY = [
    BERRY_PRIMARY,
    BERRY_SECONDARY,
    BERRY_PRIMARY_DARK,
    BERRY_SECONDARY_DARK,
    BERRY_SUCCESS,
    BERRY_ORANGE,
    BERRY_PRIMARY_200,
    BERRY_SECONDARY_200,
]

PURPLE_BLUE_SCALE = [
    [0.0, "#e3f2fd"],
    [0.3, "#90caf9"],
    [0.7, "#673ab7"],
    [1.0, "#4527a0"],
]

TEMPLATE = "plotly_white"


def apply_layout(fig: go.Figure, title: str = "") -> go.Figure:
    """Applies Enterprise Berry Design System layout, typography (+15% scale), gridlines, and breathing room."""
    fig.update_layout(
        title=dict(
            text=f"<b>{title}</b>" if title else "",
            font=dict(family="Inter, Roboto, sans-serif", size=20, color=BERRY_GREY_900),
            x=0.01,
            xanchor="left",
            y=0.96,
        ),
        template=TEMPLATE,
        colorway=COLORWAY,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=32, r=32, t=72, b=48),
        hovermode="x unified",
        hoverlabel=dict(
            bgcolor=BERRY_GREY_900,
            font_size=13,
            font_family="Inter, Roboto, sans-serif",
            font_color="#ffffff",
        ),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.08,
            xanchor="right",
            x=1,
            font=dict(family="Inter, Roboto, sans-serif", size=13, color=BERRY_GREY_700),
        ),
        font=dict(family="Inter, Roboto, sans-serif", size=13, color=BERRY_GREY_700),
        xaxis=dict(
            gridcolor=BERRY_GREY_200,
            linecolor=BERRY_GREY_200,
            tickfont=dict(color=BERRY_GREY_500, size=12),
            title_font=dict(color=BERRY_GREY_700, size=13),
        ),
        yaxis=dict(
            gridcolor=BERRY_GREY_200,
            linecolor=BERRY_GREY_200,
            tickfont=dict(color=BERRY_GREY_500, size=12),
            title_font=dict(color=BERRY_GREY_700, size=13),
        ),
    )
    return fig


def empty_figure(message: str = "No data available") -> go.Figure:
    """Renders an empty state placeholder chart styled in Berry theme."""
    fig = go.Figure()
    fig.add_annotation(
        text=message,
        showarrow=False,
        x=0.5,
        y=0.5,
        xref="paper",
        yref="paper",
        font=dict(size=15, color=BERRY_GREY_500, family="Inter, Roboto, sans-serif"),
    )
    fig.update_xaxes(visible=False)
    fig.update_yaxes(visible=False)
    return apply_layout(fig)


def monthly_spending_chart(orders: pd.DataFrame) -> go.Figure:
    spend_col = "gross_spend" if "gross_spend" in orders.columns else "amount"
    data = monthly_spending(orders, spend_col)
    if data.empty:
        return empty_figure()
    fig = go.Figure()
    fig.add_bar(
        x=data["month_period"],
        y=data["spend"],
        name="Monthly spend",
        marker_color=BERRY_PRIMARY,
        marker_line_width=0,
    )
    fig.add_scatter(
        x=data["month_period"],
        y=data["rolling_average"],
        mode="lines+markers",
        name="3-month average",
        line=dict(color=BERRY_SECONDARY, width=3.5),
        marker=dict(size=7, color=BERRY_SECONDARY_DARK),
    )
    return apply_layout(fig, "Monthly Spending Overview")


def weekly_spending_chart(orders: pd.DataFrame) -> go.Figure:
    spend_col = "gross_spend" if "gross_spend" in orders.columns else "amount"
    data = weekly_spending(orders, spend_col)
    if data.empty:
        return empty_figure()
    fig = px.line(data, x="week_start", y="spend", markers=True, color_discrete_sequence=[BERRY_PRIMARY])
    fig.update_traces(line=dict(width=3.5), marker=dict(size=7))
    return apply_layout(fig, "Weekly Spending Trend")


def daily_spending_chart(orders: pd.DataFrame) -> go.Figure:
    spend_col = "gross_spend" if "gross_spend" in orders.columns else "amount"
    data = daily_spending(orders, spend_col)
    if data.empty:
        return empty_figure()
    fig = go.Figure()
    fig.add_scatter(
        x=data["date"],
        y=data["spend"],
        mode="markers+lines",
        name="Daily spend",
        line=dict(color=BERRY_PRIMARY_200, width=1.5),
        marker=dict(size=5, color=BERRY_PRIMARY),
    )
    fig.add_scatter(
        x=data["date"],
        y=data["rolling_average"],
        mode="lines",
        name="7-day average",
        line=dict(color=BERRY_SECONDARY_DARK, width=3.5),
    )
    return apply_layout(fig, "Daily Spending Dynamics")


def spending_heatmap(orders: pd.DataFrame) -> go.Figure:
    spend_col = "gross_spend" if "gross_spend" in orders.columns else "amount"
    required = {"weekday", "month_name", spend_col}
    if orders.empty or not required.issubset(orders.columns):
        return empty_figure()
    pivot = orders.pivot_table(index="weekday", columns="month_name", values=spend_col, aggfunc="sum", fill_value=0)
    weekday_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    pivot = pivot.reindex([day for day in weekday_order if day in pivot.index])
    fig = px.imshow(pivot, text_auto=".0f", aspect="auto", color_continuous_scale=PURPLE_BLUE_SCALE)
    return apply_layout(fig, "Spending Patterns Heatmap")


def top_dimension_chart(df: pd.DataFrame, dimension: str, value: str, title: str, top_n: int = 10) -> go.Figure:
    data = group_summary(df, dimension, value, top_n=top_n)
    if data.empty:
        return empty_figure()
    fig = px.bar(
        data.sort_values("total"),
        x="total",
        y=dimension,
        orientation="h",
        hover_data=["orders", "average", "share"],
        color="average",
        color_continuous_scale=PURPLE_BLUE_SCALE,
    )
    return apply_layout(fig, title)


def platform_comparison_chart(delivery: pd.DataFrame) -> go.Figure:
    if delivery.empty or "platform" not in delivery.columns or "delivery_time_minutes" not in delivery.columns:
        return empty_figure()
    data = delivery.groupby("platform", as_index=False).agg(
        average_delivery_time=("delivery_time_minutes", "mean"),
        orders=("delivery_time_minutes", "size"),
    )
    fig = px.bar(
        data,
        x="platform",
        y="average_delivery_time",
        color="orders",
        color_continuous_scale=PURPLE_BLUE_SCALE,
    )
    return apply_layout(fig, "Platform Delivery Speed & Share")


def delivery_distribution_chart(delivery: pd.DataFrame) -> go.Figure:
    if delivery.empty or "delivery_time_minutes" not in delivery.columns:
        return empty_figure()
    fig = px.histogram(
        delivery,
        x="delivery_time_minutes",
        color="platform" if "platform" in delivery.columns else None,
        color_discrete_sequence=COLORWAY,
        marginal="box",
    )
    return apply_layout(fig, "Delivery Time Distribution Curve")


def box_or_violin(df: pd.DataFrame, x: str, y: str, title: str, violin: bool = False) -> go.Figure:
    if df.empty or x not in df.columns or y not in df.columns:
        return empty_figure()
    fig = px.violin(df, x=x, y=y, box=True, points="all", color_discrete_sequence=COLORWAY) if violin else px.box(df, x=x, y=y, points="all", color_discrete_sequence=COLORWAY)
    return apply_layout(fig, title)


def correlation_heatmap(corr: pd.DataFrame) -> go.Figure:
    if corr.empty:
        return empty_figure("Need at least two numeric columns")
    fig = px.imshow(corr, text_auto=True, zmin=-1, zmax=1, color_continuous_scale=PURPLE_BLUE_SCALE)
    return apply_layout(fig, "Correlation Matrix Heatmap")
