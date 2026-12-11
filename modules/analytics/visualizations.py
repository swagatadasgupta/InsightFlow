"""Plotly chart factories for the dashboard."""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go


def make_bar_chart(frame: pd.DataFrame, category: str, value: str | None = None) -> go.Figure:
    """Build a categorical comparison chart."""
    if value:
        grouped = frame.groupby(category, dropna=False, as_index=False)[value].mean().sort_values(value, ascending=False)
        return px.bar(grouped, x=category, y=value, title=f"Average {value} by {category}")
    counts = frame[category].value_counts(dropna=False).rename_axis(category).reset_index(name="count")
    return px.bar(counts, x=category, y="count", title=f"Count by {category}")


def make_line_chart(frame: pd.DataFrame, date_column: str, value: str) -> go.Figure:
    """Build a time trend chart."""
    trend = frame.assign(_date=pd.to_datetime(frame[date_column], errors="coerce")).dropna(subset=["_date"])
    trend = trend.groupby("_date", as_index=False)[value].mean()
    return px.line(trend, x="_date", y=value, markers=True, title=f"{value} over time")


def make_histogram(frame: pd.DataFrame, column: str) -> go.Figure:
    """Build a numerical distribution chart."""
    return px.histogram(frame, x=column, nbins=30, title=f"Distribution of {column}")


def make_scatter_chart(frame: pd.DataFrame, x_column: str, y_column: str, color: str | None = None) -> go.Figure:
    """Build a relationship chart."""
    return px.scatter(frame, x=x_column, y=y_column, color=color, title=f"{y_column} vs {x_column}")


def make_correlation_heatmap(frame: pd.DataFrame, columns: list[str]) -> go.Figure:
    """Build a correlation heatmap for numeric columns."""
    correlation = frame[columns].corr()
    return px.imshow(correlation, text_auto=".2f", zmin=-1, zmax=1, color_continuous_scale="RdBu_r", title="Correlation heatmap")

