"""Dataset loading, profiling, validation, and filtering helpers."""

from __future__ import annotations

from dataclasses import dataclass
from io import BytesIO
from typing import Any

import pandas as pd


@dataclass(frozen=True)
class ColumnProfile:
    """Detected roles for dataset columns."""

    numerical: list[str]
    categorical: list[str]
    date: list[str]


@dataclass(frozen=True)
class DataQualityReport:
    """Basic quality measures for a dataframe."""

    row_count: int
    column_count: int
    duplicate_count: int
    missing_by_column: pd.Series
    missing_total: int


def load_csv(source: BytesIO | str | bytes) -> pd.DataFrame:
    """Load a CSV and normalize empty input into a useful validation error."""
    if isinstance(source, bytes):
        source = BytesIO(source)
    frame = pd.read_csv(source)
    if len(frame.columns) == 0:
        raise ValueError("The CSV does not contain any columns.")
    if frame.empty:
        raise ValueError("The CSV does not contain any data rows.")
    return frame


def detect_column_types(frame: pd.DataFrame) -> ColumnProfile:
    """Detect numerical, categorical, and date-like columns conservatively."""
    numerical = frame.select_dtypes(include="number").columns.tolist()
    date_columns: list[str] = []
    for name in frame.columns:
        if name in numerical:
            continue
        values = frame[name].dropna()
        if not values.empty and (
            pd.api.types.is_datetime64_any_dtype(frame[name])
            or (pd.api.types.is_object_dtype(frame[name]) and _looks_like_dates(values))
        ):
            date_columns.append(name)
    categorical = [name for name in frame.columns if name not in numerical and name not in date_columns]
    return ColumnProfile(numerical=numerical, categorical=categorical, date=date_columns)


def _looks_like_dates(values: pd.Series) -> bool:
    """Return true when most non-null values parse as dates."""
    parsed = pd.to_datetime(values, errors="coerce", format="mixed")
    return bool(parsed.notna().mean() >= 0.8)


def quality_report(frame: pd.DataFrame) -> DataQualityReport:
    """Calculate missing and duplicate record counts."""
    missing_by_column = frame.isna().sum().sort_values(ascending=False)
    return DataQualityReport(
        row_count=len(frame),
        column_count=len(frame.columns),
        duplicate_count=int(frame.duplicated().sum()),
        missing_by_column=missing_by_column,
        missing_total=int(missing_by_column.sum()),
    )


def apply_filters(frame: pd.DataFrame, filters: dict[str, Any]) -> pd.DataFrame:
    """Apply exact categorical, range, and date filters without mutating input."""
    result = frame.copy()
    for column, condition in filters.items():
        if column not in result.columns or condition in (None, [], ""):
            continue
        if isinstance(condition, tuple) and len(condition) == 2:
            lower, upper = condition
            if pd.api.types.is_numeric_dtype(result[column]):
                result = result[result[column].between(lower, upper, inclusive="both")]
            else:
                dates = pd.to_datetime(result[column], errors="coerce")
                result = result[dates.between(pd.Timestamp(lower), pd.Timestamp(upper), inclusive="both")]
        elif isinstance(condition, list):
            result = result[result[column].isin(condition)]
    return result.reset_index(drop=True)


def descriptive_statistics(frame: pd.DataFrame) -> pd.DataFrame:
    """Return descriptive statistics for numeric and non-numeric columns."""
    if frame.empty:
        return pd.DataFrame()
    return frame.describe(include="all").transpose()

