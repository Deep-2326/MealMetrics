from __future__ import annotations

from dataclasses import dataclass, field
from typing import Iterable

import pandas as pd


CANONICAL_COLUMNS = {
    "order_id": {"order no", "order no.", "order id", "id"},
    "date": {"date", "order date", "ordered date", "created at"},
    "restaurant": {"restaurant", "restaurant name", "vendor", "merchant"},
    "items": {"items", "item", "dish", "food item", "order items"},
    "amount": {"amount", "order amount", "total", "total amount", "price", "bill"},
    "cuisine": {"category", "cuisine", "food category"},
    "time_of_day": {"time_of_day", "time of day", "timeslot", "meal time"},
    "time": {"time", "order time"},
    "delivery_charge": {"delivery_charge", "delivery charge", "delivery fee"},
    "tip": {"tip", "tips"},
    "payment_method": {"payment_method", "payment method", "payment"},
    "platform": {"platform", "app", "service"},
    "day_type": {"day type", "weekday/weekend"},
    "delivery_time_hours": {"delivery time (hrs)", "delivery time hrs", "delivery hours"},
    "delivery_time_minutes": {
        "delivery time (mins)",
        "delivery time mins",
        "delivery minutes",
        "delivery_time",
    },
}

NUMERIC_COLUMNS = {
    "amount",
    "delivery_charge",
    "tip",
    "delivery_time_hours",
    "delivery_time_minutes",
}

TEXT_COLUMNS = {
    "restaurant",
    "items",
    "cuisine",
    "time_of_day",
    "payment_method",
    "platform",
    "day_type",
}


@dataclass(frozen=True)
class DatasetProfile:
    row_count: int
    columns: list[str]
    available_dimensions: list[str]
    available_metrics: list[str]
    warnings: list[str] = field(default_factory=list)


def normalize_column_name(column: str) -> str:
    compact = " ".join(str(column).strip().replace("_", " ").split()).lower()
    for canonical, aliases in CANONICAL_COLUMNS.items():
        if compact in aliases:
            return canonical
    return compact.replace(" ", "_").replace(".", "")


def normalize_columns(df: pd.DataFrame) -> pd.DataFrame:
    renamed = df.rename(columns={column: normalize_column_name(column) for column in df.columns})
    return renamed.loc[:, ~renamed.columns.duplicated()].copy()


def profile_dataset(df: pd.DataFrame) -> DatasetProfile:
    warnings: list[str] = []
    columns = list(df.columns)
    metrics = sorted([column for column in columns if column in NUMERIC_COLUMNS])
    dimensions = sorted([column for column in columns if column in TEXT_COLUMNS or column == "date"])

    if "amount" not in columns and "delivery_time_minutes" not in columns:
        warnings.append("No spend or delivery-time metric was detected.")
    if "date" not in columns:
        warnings.append("No date column was detected; time-series views will be limited.")
    if "restaurant" not in columns:
        warnings.append("No restaurant column was detected; restaurant views will be limited.")

    return DatasetProfile(
        row_count=len(df),
        columns=columns,
        available_dimensions=dimensions,
        available_metrics=metrics,
        warnings=warnings,
    )


def require_any_column(df: pd.DataFrame, candidates: Iterable[str]) -> None:
    if not any(column in df.columns for column in candidates):
        readable = ", ".join(candidates)
        raise ValueError(f"Expected at least one of these columns: {readable}")

