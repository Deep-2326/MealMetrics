from __future__ import annotations

import pandas as pd
from sklearn.linear_model import LinearRegression

from mealmetrics.analysis.analytics import monthly_spending


def forecast_monthly_spend(orders: pd.DataFrame, periods: int = 3) -> pd.DataFrame:
    spend_col = "gross_spend" if "gross_spend" in orders.columns else "amount"
    monthly = monthly_spending(orders, spend_col)
    if len(monthly) < 3:
        return pd.DataFrame(columns=["month_period", "forecast_spend"])

    model = LinearRegression()
    x = pd.DataFrame({"period_index": range(len(monthly))})
    y = monthly["spend"]
    model.fit(x, y)

    last_period = pd.Period(monthly["month_period"].iloc[-1], freq="M")
    future_rows = []
    for step in range(1, periods + 1):
        period = last_period + step
        prediction = float(model.predict(pd.DataFrame({"period_index": [len(monthly) + step - 1]}))[0])
        future_rows.append({"month_period": str(period), "forecast_spend": max(prediction, 0)})
    return pd.DataFrame(future_rows)

