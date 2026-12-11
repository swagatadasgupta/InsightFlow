"""Deterministic, data-driven insight generation."""

from __future__ import annotations

from typing import Any

import pandas as pd

from .data_processing import ColumnProfile, quality_report


def generate_insights(frame: pd.DataFrame, profile: ColumnProfile | None = None) -> list[str]:
    """Generate human-readable observations backed by calculations in ``frame``."""
    if frame.empty:
        return ["No rows match the current filters. Adjust the filters to generate insights."]
    profile = profile or _profile_from_frame(frame)
    report = quality_report(frame)
    insights: list[str] = [f"The filtered dataset contains {report.row_count:,} rows across {report.column_count} columns."]
    if report.missing_total:
        worst_column = str(report.missing_by_column.index[0])
        worst_count = int(report.missing_by_column.iloc[0])
        insights.append(f"{report.missing_total:,} missing values are present; '{worst_column}' has the most ({worst_count:,}).")
    else:
        insights.append("The filtered dataset has no missing values.")
    if report.duplicate_count:
        insights.append(f"There are {report.duplicate_count:,} duplicate records in the filtered dataset.")
    if profile.numerical:
        column = profile.numerical[0]
        values = frame[column].dropna()
        if not values.empty:
            insights.append(f"'{column}' ranges from {values.min():,.2f} to {values.max():,.2f} with an average of {values.mean():,.2f}.")
    if profile.categorical:
        column = profile.categorical[0]
        counts = frame[column].value_counts(dropna=True)
        if not counts.empty:
            insights.append(f"'{counts.index[0]}' is the most frequent '{column}' value ({int(counts.iloc[0]):,} rows).")
    if len(profile.numerical) >= 2:
        correlation = frame[profile.numerical].corr().abs().where(lambda values: values < 1).stack()
        if not correlation.empty:
            left, right = correlation.idxmax()
            insights.append(f"The strongest non-self numeric relationship is between '{left}' and '{right}' (absolute correlation {correlation.max():.2f}).")
    return insights


def _profile_from_frame(frame: pd.DataFrame) -> ColumnProfile:
    numerical = frame.select_dtypes(include="number").columns.tolist()
    categorical = [column for column in frame.columns if column not in numerical]
    return ColumnProfile(numerical=numerical, categorical=categorical, date=[])

