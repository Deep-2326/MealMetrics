from __future__ import annotations

import pandas as pd

from mealmetrics.analysis.analytics import (
    group_summary,
    monthly_spending,
    safe_mean,
    safe_mode,
    weekday_weekend_comparison,
)


def percent_delta(a: float, b: float) -> float:
    if b == 0:
        return 0.0
    return ((a - b) / b) * 100


def generate_insights(orders: pd.DataFrame, delivery: pd.DataFrame, limit: int = 8) -> list[str]:
    insights: list[str] = []
    spend_col = "gross_spend" if "gross_spend" in orders.columns else "amount"

    if not orders.empty and spend_col in orders.columns:
        monthly = monthly_spending(orders, spend_col)
        if len(monthly) >= 2:
            first = float(monthly.iloc[0]["spend"])
            last = float(monthly.iloc[-1]["spend"])
            direction = "increased" if last >= first else "decreased"
            insights.append(
                f"Monthly spending {direction} by {abs(percent_delta(last, first)):.1f}% from "
                f"{monthly.iloc[0]['month_period']} to {monthly.iloc[-1]['month_period']}."
            )

        day_type = weekday_weekend_comparison(orders, spend_col)
        if {"Weekday", "Weekend"}.issubset(set(day_type.get("day_type", []))):
            weekday_avg = float(day_type.loc[day_type["day_type"] == "Weekday", "average"].iloc[0])
            weekend_avg = float(day_type.loc[day_type["day_type"] == "Weekend", "average"].iloc[0])
            if weekday_avg and weekend_avg:
                stronger = "weekends" if weekend_avg > weekday_avg else "weekdays"
                delta = abs(percent_delta(weekend_avg, weekday_avg))
                insights.append(f"Average order value is {delta:.1f}% higher on {stronger}.")

        if "cuisine" in orders.columns:
            cuisine = safe_mode(orders, "cuisine")
            cuisine_share = (orders["cuisine"] == cuisine).mean() * 100 if cuisine != "Unavailable" else 0
            if cuisine != "Unavailable":
                insights.append(f"{cuisine} is the leading cuisine, representing {cuisine_share:.1f}% of orders.")

        if "restaurant" in orders.columns:
            restaurants = group_summary(orders, "restaurant", spend_col, top_n=3)
            if not restaurants.empty:
                top = restaurants.iloc[0]
                insights.append(
                    f"{top['restaurant']} leads restaurant spend with {top['orders']} orders "
                    f"and {top['share']:.1%} of tracked spending."
                )

        if "delivery_charge" in orders.columns:
            charge_ratio = orders["delivery_charge"].sum() / orders[spend_col].sum() if orders[spend_col].sum() else 0
            insights.append(f"Delivery charges account for {charge_ratio:.1%} of total tracked spend.")

        if "payment_method" in orders.columns:
            payment = safe_mode(orders, "payment_method")
            if payment != "Unavailable":
                insights.append(f"{payment} is the most used payment method.")

    if not delivery.empty and "delivery_time_minutes" in delivery.columns:
        if "platform" in delivery.columns:
            platform_speed = delivery.groupby("platform")["delivery_time_minutes"].mean().sort_values()
            if not platform_speed.empty:
                fastest = platform_speed.index[0]
                slowest = platform_speed.index[-1]
                gap = platform_speed.iloc[-1] - platform_speed.iloc[0]
                insights.append(f"{fastest} is the fastest platform on average, {gap:.1f} minutes ahead of {slowest}.")

        if "day_type" in delivery.columns:
            delivery_day = weekday_weekend_comparison(delivery, "delivery_time_minutes")
            if {"Weekday", "Weekend"}.issubset(set(delivery_day.get("day_type", []))):
                weekday = float(delivery_day.loc[delivery_day["day_type"] == "Weekday", "average"].iloc[0])
                weekend = float(delivery_day.loc[delivery_day["day_type"] == "Weekend", "average"].iloc[0])
                slower = "weekends" if weekend > weekday else "weekdays"
                insights.append(f"Deliveries are {abs(weekend - weekday):.1f} minutes slower on {slower}.")

        if "time_of_day" in delivery.columns:
            slot_speed = delivery.groupby("time_of_day")["delivery_time_minutes"].mean().sort_values()
            if len(slot_speed) >= 2:
                insights.append(
                    f"{slot_speed.index[0]} has the fastest delivery window at "
                    f"{slot_speed.iloc[0]:.1f} minutes on average."
                )

        avg_time = safe_mean(delivery, "delivery_time_minutes")
        if avg_time:
            insights.append(f"Overall average delivery time is {avg_time:.1f} minutes.")

    return insights[:limit] or ["Upload a dataset with spend or delivery-time fields to generate personal insights."]

