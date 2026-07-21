import pandas as pd

from mealmetrics.analysis.processing import clean_dataframe, process_files


def test_clean_dataframe_normalizes_columns_and_engineers_features():
    raw = pd.DataFrame(
        {
            "Date": ["2025-02-03", "bad-date"],
            "Restaurant": ["Punjab Kitchen", "Broken Row"],
            "Amount": ["310", "x"],
            "Category": ["North Indian", "Quick Bites"],
            "Time_of_Day": ["Night", "Morning"],
            "Delivery_Charge": ["60", "10"],
            "Tip": ["15", "0"],
        }
    )

    cleaned = clean_dataframe(raw)

    assert list(cleaned["restaurant"]) == ["Punjab Kitchen"]
    assert cleaned["amount"].iloc[0] == 310
    assert cleaned["gross_spend"].iloc[0] == 385
    assert cleaned["month_period"].iloc[0] == "2025-02"
    assert cleaned["day_type"].iloc[0] == "Weekday"


def test_process_files_splits_order_and_delivery_frames(tmp_path):
    orders = tmp_path / "orders.csv"
    orders.write_text("Date,Restaurant,Amount,Category\n2025-02-03,A,100,North Indian\n")
    delivery = tmp_path / "delivery.csv"
    delivery.write_text("Platform,Restaurant,Delivery Time (mins),Day Type\nZomato,A,30,Weekday\n")

    processed = process_files([str(orders), str(delivery)])

    assert len(processed.orders) == 1
    assert len(processed.delivery) == 1
    assert "gross_spend" in processed.orders.columns
    assert "delivery_time_hours" in processed.delivery.columns


def test_clean_dataframe_handles_mixed_date_formats_and_flags_duplicates():
    raw = pd.DataFrame(
        {
            "Date": ["2025-02-03", "2025-02-03 0:00:00", "2025-02-03"],
            "Restaurant": ["A", "B", "A"],
            "Amount": [100, 200, 100],
        }
    )

    cleaned = clean_dataframe(raw)

    assert len(cleaned) == 3
    assert cleaned["date"].notna().all()
    assert cleaned["duplicate_record"].tolist() == [True, False, True]
