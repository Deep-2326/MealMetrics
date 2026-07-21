from __future__ import annotations

import numpy as np
import pandas as pd
from scipy import stats
import statsmodels.api as sm


def safe_sum(df: pd.DataFrame, column: str) -> float:
    return float(df[column].sum()) if column in df.columns and not df.empty else 0.0


def safe_mean(df: pd.DataFrame, column: str) -> float:
    return float(df[column].mean()) if column in df.columns and not df.empty else 0.0


def safe_mode(df: pd.DataFrame, column: str) -> str:
    if column not in df.columns or df.empty:
        return "Unavailable"
    values = df[column].dropna()
    if values.empty:
        return "Unavailable"
    return str(values.mode().iloc[0])


def overview_metrics(orders: pd.DataFrame, delivery: pd.DataFrame) -> dict[str, object]:
    spend_col = "gross_spend" if "gross_spend" in orders.columns else "amount"
    monthly = monthly_spending(orders, spend_col)

    return {
        "total_orders": int(len(orders)) if not orders.empty else int(len(delivery)),
        "total_spending": safe_sum(orders, spend_col),
        "average_order_value": safe_mean(orders, spend_col),
        "average_delivery_time": safe_mean(delivery, "delivery_time_minutes"),
        "most_ordered_restaurant": safe_mode(orders if not orders.empty else delivery, "restaurant"),
        "favorite_platform": safe_mode(delivery, "platform"),
        "favorite_cuisine": safe_mode(orders, "cuisine"),
        "most_expensive_order": float(orders[spend_col].max()) if spend_col in orders.columns and not orders.empty else 0,
        "cheapest_order": float(orders[spend_col].min()) if spend_col in orders.columns and not orders.empty else 0,
        "average_monthly_spend": float(monthly["spend"].mean()) if not monthly.empty else 0,
        "highest_spending_month": month_extreme(monthly, "max"),
        "lowest_spending_month": month_extreme(monthly, "min"),
    }


def month_extreme(monthly: pd.DataFrame, method: str) -> str:
    if monthly.empty:
        return "Unavailable"
    index = monthly["spend"].idxmax() if method == "max" else monthly["spend"].idxmin()
    row = monthly.loc[index]
    return f"{row['month_period']} ({row['spend']:.0f})"


def monthly_spending(df: pd.DataFrame, spend_col: str = "gross_spend") -> pd.DataFrame:
    if df.empty or "date" not in df.columns or spend_col not in df.columns:
        return pd.DataFrame(columns=["month_period", "spend", "orders", "average_order_value"])
    result = (
        df.groupby("month_period", as_index=False)
        .agg(spend=(spend_col, "sum"), orders=(spend_col, "size"), average_order_value=(spend_col, "mean"))
        .sort_values("month_period")
    )
    result["growth_rate"] = result["spend"].pct_change().replace([np.inf, -np.inf], np.nan)
    result["rolling_average"] = result["spend"].rolling(window=3, min_periods=1).mean()
    return result


def weekly_spending(df: pd.DataFrame, spend_col: str = "gross_spend") -> pd.DataFrame:
    if df.empty or "date" not in df.columns or spend_col not in df.columns:
        return pd.DataFrame(columns=["week_start", "spend", "orders"])
    weekly = df.set_index("date").resample("W-MON")[spend_col].agg(["sum", "size"]).reset_index()
    weekly.columns = ["week_start", "spend", "orders"]
    return weekly


def daily_spending(df: pd.DataFrame, spend_col: str = "gross_spend") -> pd.DataFrame:
    if df.empty or "date" not in df.columns or spend_col not in df.columns:
        return pd.DataFrame(columns=["date", "spend", "orders", "rolling_average"])
    daily = df.groupby("date", as_index=False).agg(spend=(spend_col, "sum"), orders=(spend_col, "size"))
    daily = daily.sort_values("date")
    daily["rolling_average"] = daily["spend"].rolling(window=7, min_periods=1).mean()
    return daily


def group_summary(df: pd.DataFrame, group_col: str, value_col: str, top_n: int = 10) -> pd.DataFrame:
    if df.empty or group_col not in df.columns or value_col not in df.columns:
        return pd.DataFrame(columns=[group_col, "orders", "total", "average", "median", "share"])
    summary = (
        df.groupby(group_col, dropna=False)[value_col]
        .agg(orders="size", total="sum", average="mean", median="median")
        .reset_index()
    )
    total = summary["total"].sum()
    summary["share"] = np.where(total > 0, summary["total"] / total, 0)
    return summary.sort_values(["total", "orders"], ascending=False).head(top_n)


def restaurant_rankings(orders: pd.DataFrame) -> pd.DataFrame:
    spend_col = "gross_spend" if "gross_spend" in orders.columns else "amount"
    if orders.empty or "restaurant" not in orders.columns or spend_col not in orders.columns:
        return pd.DataFrame()
    ranked = group_summary(orders, "restaurant", spend_col, top_n=100)
    ranked["spend_rank"] = ranked["total"].rank(method="dense", ascending=False).astype(int)
    ranked["frequency_rank"] = ranked["orders"].rank(method="dense", ascending=False).astype(int)
    ranked["value_score"] = (ranked["orders"].rank(pct=True) + ranked["average"].rank(pct=True)) / 2
    return ranked.sort_values("spend_rank")


def delivery_summary(delivery: pd.DataFrame) -> dict[str, object]:
    if delivery.empty or "delivery_time_minutes" not in delivery.columns:
        return {}
    series = delivery["delivery_time_minutes"].dropna()
    if series.empty:
        return {}
    z_scores = np.abs(stats.zscore(series, nan_policy="omit"))
    return {
        "average": float(series.mean()),
        "median": float(series.median()),
        "fastest": float(series.min()),
        "slowest": float(series.max()),
        "std_dev": float(series.std(ddof=1)),
        "outlier_count": int(np.sum(z_scores > 2)) if len(series) > 2 else 0,
    }


def correlation_matrix(df: pd.DataFrame) -> pd.DataFrame:
    numeric = df.select_dtypes(include=[np.number])
    if numeric.shape[1] < 2:
        return pd.DataFrame()
    return numeric.corr(numeric_only=True).round(3)


def distribution_stats(df: pd.DataFrame, column: str) -> dict[str, float]:
    if df.empty or column not in df.columns:
        return {}
    series = df[column].dropna()
    if series.empty:
        return {}
    return {
        "mean": float(series.mean()),
        "median": float(series.median()),
        "std_dev": float(series.std(ddof=1)),
        "skewness": float(stats.skew(series)) if len(series) > 2 else 0.0,
        "kurtosis": float(stats.kurtosis(series)) if len(series) > 3 else 0.0,
        "q1": float(series.quantile(0.25)),
        "q3": float(series.quantile(0.75)),
    }


def detect_outliers_iqr(df: pd.DataFrame, column: str) -> pd.DataFrame:
    if df.empty or column not in df.columns:
        return pd.DataFrame()
    series = df[column].dropna()
    if series.empty:
        return pd.DataFrame()
    q1 = series.quantile(0.25)
    q3 = series.quantile(0.75)
    iqr = q3 - q1
    lower = q1 - 1.5 * iqr
    upper = q3 + 1.5 * iqr
    return df[(df[column] < lower) | (df[column] > upper)].copy()


def weekday_weekend_comparison(df: pd.DataFrame, value_col: str) -> pd.DataFrame:
    if df.empty or "day_type" not in df.columns or value_col not in df.columns:
        return pd.DataFrame(columns=["day_type", "average", "total", "orders"])
    return (
        df.groupby("day_type", as_index=False)[value_col]
        .agg(average="mean", total="sum", orders="size")
        .sort_values("day_type")
    )


def trend_analysis(df: pd.DataFrame, value_col: str) -> dict[str, float]:
    if df.empty or "date" not in df.columns or value_col not in df.columns:
        return {}
    ordered = df.dropna(subset=["date", value_col]).sort_values("date").copy()
    if len(ordered) < 3:
        return {}

    ordered["period_index"] = range(len(ordered))
    x = sm.add_constant(ordered["period_index"])
    model = sm.OLS(ordered[value_col], x).fit()
    return {
        "slope_per_order": float(model.params["period_index"]),
        "p_value": float(model.pvalues["period_index"]),
        "r_squared": float(model.rsquared),
    }
