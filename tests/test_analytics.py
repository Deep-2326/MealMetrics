import pandas as pd

from mealmetrics.analysis.analytics import monthly_spending, overview_metrics, trend_analysis
from mealmetrics.analysis.forecasting import forecast_monthly_spend
from mealmetrics.analysis.insights import generate_insights


def test_monthly_spending_adds_growth_and_rolling_average():
    df = pd.DataFrame(
        {
            "date": pd.to_datetime(["2025-01-01", "2025-02-01", "2025-03-01"]),
            "month_period": ["2025-01", "2025-02", "2025-03"],
            "gross_spend": [100, 200, 300],
        }
    )

    result = monthly_spending(df)

    assert result["spend"].tolist() == [100, 200, 300]
    assert result["growth_rate"].round(2).tolist()[1:] == [1.0, 0.5]
    assert result["rolling_average"].tolist()[-1] == 200


def test_overview_and_insights_are_dataset_backed():
    orders = pd.DataFrame(
        {
            "restaurant": ["A", "A", "B"],
            "cuisine": ["North Indian", "North Indian", "Quick Bites"],
            "payment_method": ["UPI", "UPI", "Card"],
            "day_type": ["Weekday", "Weekend", "Weekend"],
            "month_period": ["2025-01", "2025-02", "2025-03"],
            "date": pd.to_datetime(["2025-01-01", "2025-02-01", "2025-03-01"]),
            "gross_spend": [100, 150, 300],
            "delivery_charge": [10, 10, 20],
        }
    )
    delivery = pd.DataFrame(
        {
            "platform": ["Zomato", "Swiggy"],
            "delivery_time_minutes": [30, 40],
            "day_type": ["Weekday", "Weekend"],
            "time_of_day": ["Morning", "Evening"],
        }
    )

    metrics = overview_metrics(orders, delivery)
    insights = generate_insights(orders, delivery)

    assert metrics["total_orders"] == 3
    assert metrics["favorite_platform"] == "Swiggy"
    assert any("North Indian" in insight for insight in insights)
    assert any("fastest platform" in insight for insight in insights)


def test_forecast_and_trend_analysis_return_numeric_results():
    orders = pd.DataFrame(
        {
            "date": pd.to_datetime(["2025-01-01", "2025-02-01", "2025-03-01", "2025-04-01"]),
            "month_period": ["2025-01", "2025-02", "2025-03", "2025-04"],
            "gross_spend": [100.0, 200.0, 300.0, 400.0],
        }
    )

    forecast = forecast_monthly_spend(orders, periods=2)
    trend = trend_analysis(orders, "gross_spend")

    assert forecast["month_period"].tolist() == ["2025-05", "2025-06"]
    assert forecast["forecast_spend"].iloc[0] > 0
    assert trend["slope_per_order"] > 0
    assert 0 <= trend["r_squared"] <= 1
