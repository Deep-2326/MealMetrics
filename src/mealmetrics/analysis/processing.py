from __future__ import annotations

import calendar
from dataclasses import dataclass
from typing import BinaryIO

import numpy as np
import pandas as pd

from mealmetrics.analysis.schema import NUMERIC_COLUMNS, TEXT_COLUMNS, normalize_columns, profile_dataset


TIME_SLOT_ORDER = ["Morning", "Afternoon", "Evening", "Night", "Late Night", "Unknown"]
WEEKDAY_ORDER = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


@dataclass(frozen=True)
class ProcessedData:
    orders: pd.DataFrame
    delivery: pd.DataFrame
    combined: pd.DataFrame
    quality: pd.DataFrame
    warnings: list[str]


def read_csv_file(file: str | BinaryIO) -> pd.DataFrame:
    return pd.read_csv(file)


def clean_dataframe(raw_df: pd.DataFrame) -> pd.DataFrame:
    df = normalize_columns(raw_df)
    df = df.dropna(how="all").copy()
    df["duplicate_record"] = df.duplicated(keep=False)

    for column in NUMERIC_COLUMNS.intersection(df.columns):
        df[column] = pd.to_numeric(df[column], errors="coerce")

    for column in TEXT_COLUMNS.intersection(df.columns):
        df[column] = (
            df[column]
            .astype("string")
            .str.strip()
            .replace({"": pd.NA, "nan": pd.NA, "None": pd.NA})
        )

    if "date" in df.columns:
        df["date"] = pd.to_datetime(df["date"], errors="coerce", format="mixed")
        df = df.dropna(subset=["date"]).copy()

    if "delivery_time_minutes" not in df.columns and "delivery_time_hours" in df.columns:
        df["delivery_time_minutes"] = df["delivery_time_hours"] * 60

    if "delivery_time_hours" not in df.columns and "delivery_time_minutes" in df.columns:
        df["delivery_time_hours"] = df["delivery_time_minutes"] / 60

    for column in ["amount", "delivery_charge", "tip", "delivery_time_minutes"]:
        if column in df.columns:
            df[column] = df[column].clip(lower=0)

    return engineer_features(df)


def engineer_features(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    if "amount" in df.columns:
        charges = df["delivery_charge"] if "delivery_charge" in df.columns else 0
        tips = df["tip"] if "tip" in df.columns else 0
        df["gross_spend"] = df["amount"].fillna(0) + pd.Series(charges).fillna(0) + pd.Series(tips).fillna(0)
        df["tip_rate"] = np.where(df["amount"].fillna(0) > 0, df.get("tip", 0) / df["amount"], 0)

    if "date" in df.columns:
        df["year"] = df["date"].dt.year
        df["month"] = df["date"].dt.month
        df["month_name"] = df["date"].dt.month_name()
        df["month_period"] = df["date"].dt.to_period("M").astype(str)
        df["week"] = df["date"].dt.isocalendar().week.astype(int)
        df["weekday"] = df["date"].dt.day_name()
        df["weekday_number"] = df["date"].dt.weekday
        df["day"] = df["date"].dt.day
        df["is_weekend"] = df["weekday_number"].isin([5, 6])
        inferred_day_type = pd.Series(
            np.where(df["is_weekend"], "Weekend", "Weekday"),
            index=df.index,
            dtype="string",
        )
        df["day_type"] = df.get("day_type", pd.Series(index=df.index, dtype="string"))
        df["day_type"] = df["day_type"].fillna(inferred_day_type)

    if "time" in df.columns:
        parsed_time = pd.to_datetime(df["time"], errors="coerce")
        df["hour"] = parsed_time.dt.hour
        df["time_of_day"] = df.get("time_of_day", pd.Series(index=df.index, dtype="string"))
        df["time_of_day"] = df["time_of_day"].fillna(df["hour"].map(hour_to_slot))

    if "time_of_day" in df.columns:
        df["time_of_day"] = df["time_of_day"].map(normalize_time_slot).fillna("Unknown")

    return df


def hour_to_slot(hour: float | int | None) -> str:
    if pd.isna(hour):
        return "Unknown"
    hour = int(hour)
    if 5 <= hour < 12:
        return "Morning"
    if 12 <= hour < 17:
        return "Afternoon"
    if 17 <= hour < 22:
        return "Evening"
    if 22 <= hour <= 23:
        return "Night"
    return "Late Night"


def normalize_time_slot(value: object) -> str:
    if pd.isna(value):
        return "Unknown"
    normalized = str(value).replace("_", " ").strip().title()
    aliases = {
        "Late Night": "Late Night",
        "Night": "Night",
        "Morning": "Morning",
        "Afternoon": "Afternoon",
        "Evening": "Evening",
    }
    return aliases.get(normalized, normalized or "Unknown")


def split_dataset(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    has_order_signal = any(column in df.columns for column in ["amount", "date", "cuisine", "payment_method"])
    has_delivery_signal = "delivery_time_minutes" in df.columns or "platform" in df.columns

    orders = df.copy() if has_order_signal else pd.DataFrame()
    delivery = df.copy() if has_delivery_signal else pd.DataFrame()
    return orders, delivery


def process_files(files: list[str | BinaryIO]) -> ProcessedData:
    cleaned_frames = [clean_dataframe(read_csv_file(file)) for file in files]
    if not cleaned_frames:
        return ProcessedData(pd.DataFrame(), pd.DataFrame(), pd.DataFrame(), pd.DataFrame(), [])

    orders_parts: list[pd.DataFrame] = []
    delivery_parts: list[pd.DataFrame] = []
    warnings: list[str] = []

    for frame in cleaned_frames:
        profile = profile_dataset(frame)
        warnings.extend(profile.warnings)
        orders, delivery = split_dataset(frame)
        if not orders.empty:
            orders_parts.append(orders)
        if not delivery.empty:
            delivery_parts.append(delivery)

    orders_df = pd.concat(orders_parts, ignore_index=True) if orders_parts else pd.DataFrame()
    delivery_df = pd.concat(delivery_parts, ignore_index=True) if delivery_parts else pd.DataFrame()
    combined_df = pd.concat(cleaned_frames, ignore_index=True, sort=False)
    quality_df = data_quality_report(combined_df)

    return ProcessedData(orders_df, delivery_df, combined_df, quality_df, sorted(set(warnings)))


def data_quality_report(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty:
        return pd.DataFrame(columns=["column", "missing", "missing_rate", "unique_values", "dtype"])

    rows = []
    for column in df.columns:
        rows.append(
            {
                "column": column,
                "missing": int(df[column].isna().sum()),
                "missing_rate": round(float(df[column].isna().mean()), 4),
                "unique_values": int(df[column].nunique(dropna=True)),
                "dtype": str(df[column].dtype),
            }
        )
    return pd.DataFrame(rows).sort_values(["missing_rate", "column"], ascending=[False, True])


def month_sort_key(month_name: str) -> int:
    try:
        return list(calendar.month_name).index(month_name)
    except ValueError:
        return 13
