"""InsightFlow Streamlit application."""

from __future__ import annotations

import hashlib
from pathlib import Path

import pandas as pd
import streamlit as st

from modules.analytics.data_processing import (
    apply_filters,
    detect_column_types,
    descriptive_statistics,
    load_csv,
    quality_report,
)
from modules.analytics.insights import generate_insights
from modules.analytics.visualizations import (
    make_bar_chart,
    make_correlation_heatmap,
    make_histogram,
    make_line_chart,
    make_scatter_chart,
)


st.set_page_config(page_title="InsightFlow", page_icon="📊", layout="wide", initial_sidebar_state="expanded")


@st.cache_data
def load_sample_data() -> pd.DataFrame:
    return load_csv(Path(__file__).parent / "data" / "sample_data.csv")


def initialize_state() -> None:
    if "data" not in st.session_state:
        st.session_state.data = None
    if "dataset_signature" not in st.session_state:
        st.session_state.dataset_signature = None


def _filter_defaults(frame: pd.DataFrame, profile) -> dict[str, object]:
    """Build widget values that represent an unfiltered view of ``frame``."""
    defaults: dict[str, object] = {f"filter_{column}": [] for column in profile.categorical}
    for column in profile.numerical:
        values = frame[column].dropna()
        if not values.empty and float(values.min()) != float(values.max()):
            defaults[f"range_{column}"] = (float(values.min()), float(values.max()))
    for column in profile.date:
        dates = pd.to_datetime(frame[column], errors="coerce").dropna()
        if not dates.empty and dates.min().date() != dates.max().date():
            defaults[f"date_{column}"] = (dates.min().date(), dates.max().date())
    return defaults


def _reset_filter_state(defaults: dict[str, object]) -> None:
    """Reset widget keys before Streamlit reruns the script."""
    for key in list(st.session_state):
        if key.startswith(("filter_", "range_", "date_")):
            del st.session_state[key]
    st.session_state.update(defaults)


def _clear_filter_state() -> None:
    """Clear widget values that belong to the previous dataset."""
    for key in list(st.session_state):
        if key.startswith(("filter_", "range_", "date_")):
            del st.session_state[key]


def render_data_table(
    frame: pd.DataFrame,
    *,
    hide_index: bool = False,
    center_numeric: bool = False,
) -> None:
    """Render a responsive native dataframe with readable minimum column widths."""
    alignment = "center" if center_numeric else None
    column_config = {}
    for column in frame.columns:
        if pd.api.types.is_numeric_dtype(frame[column]):
            column_config[str(column)] = st.column_config.NumberColumn(
                width=200,
                alignment=alignment,
            )
        else:
            column_config[str(column)] = st.column_config.Column(
                width=200,
                alignment=alignment,
            )
    st.dataframe(
        frame,
        width="stretch",
        height=420,
        hide_index=hide_index,
        column_config=column_config,
    )


def render_sidebar(frame: pd.DataFrame | None) -> pd.DataFrame | None:
    st.sidebar.header("Data source")
    uploaded = st.sidebar.file_uploader("Upload a CSV file", type=["csv"])
    upload_signature = None
    if uploaded is not None:
        payload = uploaded.getvalue()
        upload_signature = hashlib.sha256(payload).hexdigest()
        try:
            frame = load_csv(payload)
            st.sidebar.success(f"Loaded {uploaded.name}")
        except (ValueError, pd.errors.EmptyDataError, pd.errors.ParserError, UnicodeDecodeError) as error:
            st.sidebar.error(f"Could not load CSV: {error}")
            frame = None
    else:
        st.sidebar.caption("Upload a CSV file to begin exploring your data.")
    if st.session_state.dataset_signature != upload_signature:
        _clear_filter_state()
        st.session_state.dataset_signature = upload_signature
    st.sidebar.divider()
    st.sidebar.header("Filters")
    if frame is None:
        return None
    profile = detect_column_types(frame)
    defaults = _filter_defaults(frame, profile)
    filters: dict[str, object] = {}
    for column in profile.categorical:
        options = sorted(frame[column].dropna().astype(str).unique().tolist())
        selected = st.sidebar.multiselect(column, options, default=[], key=f"filter_{column}")
        if selected:
            filters[column] = selected
    for column in profile.numerical:
        values = frame[column].dropna()
        if not values.empty and float(values.min()) != float(values.max()):
            bounds = st.sidebar.slider(column, float(values.min()), float(values.max()), (float(values.min()), float(values.max())), key=f"range_{column}")
            if bounds != (float(values.min()), float(values.max())):
                filters[column] = bounds
    for column in profile.date:
        dates = pd.to_datetime(frame[column], errors="coerce").dropna()
        if not dates.empty and dates.min().date() != dates.max().date():
            bounds = st.sidebar.date_input(column, (dates.min().date(), dates.max().date()), key=f"date_{column}")
            if isinstance(bounds, tuple) and len(bounds) == 2 and bounds[0] != bounds[1]:
                filters[column] = bounds
    st.sidebar.button("Reset filters", use_container_width=True, on_click=_reset_filter_state, args=(defaults,))
    return apply_filters(frame, filters)


def render_dashboard(frame: pd.DataFrame | None) -> None:
    st.title("InsightFlow")
    st.caption("Explore your data, find patterns, and communicate insights — without writing code.")
    if frame is None:
        st.info("Welcome to InsightFlow. Upload a valid CSV file in the sidebar to begin analyzing your data.")
        return
    if frame.empty:
        st.warning("No rows match the current filters. Reset or adjust the filters in the sidebar.")
        return
    profile = detect_column_types(frame)
    report = quality_report(frame)
    kpis = st.columns(4)
    kpis[0].metric("Rows", f"{report.row_count:,}")
    kpis[1].metric("Columns", report.column_count)
    kpis[2].metric("Missing values", f"{report.missing_total:,}")
    kpis[3].metric("Duplicate rows", f"{report.duplicate_count:,}")
    overview, quality, charts = st.tabs(["Overview", "Data quality", "Visualizations"])
    with overview:
        st.subheader("Generated insights")
        for insight in generate_insights(frame, profile):
            st.info(insight, icon="💡")
        st.subheader("Dataset preview")
        render_data_table(frame, hide_index=True, center_numeric=True)
        st.download_button("Download filtered CSV", frame.to_csv(index=False).encode("utf-8"), "insightflow_filtered.csv", "text/csv")
        st.subheader("Descriptive statistics")
        render_data_table(descriptive_statistics(frame))
    with quality:
        st.subheader("Missing values by column")
        missing = report.missing_by_column[report.missing_by_column > 0]
        if missing.empty:
            st.success("No missing values found in the filtered dataset.")
        else:
            st.bar_chart(missing)
    with charts:
        render_charts(frame, profile)


def render_charts(frame: pd.DataFrame, profile) -> None:
    chart_type = st.selectbox("Chart type", ["Bar chart", "Line chart", "Histogram", "Scatter plot", "Correlation heatmap"])
    try:
        if chart_type == "Bar chart" and profile.categorical:
            category = st.selectbox("Category", profile.categorical)
            value = st.selectbox("Numeric measure (optional)", ["Count"] + profile.numerical)
            st.plotly_chart(make_bar_chart(frame, category, None if value == "Count" else value), use_container_width=True)
        elif chart_type == "Line chart" and profile.date and profile.numerical:
            st.plotly_chart(make_line_chart(frame, st.selectbox("Date column", profile.date), st.selectbox("Measure", profile.numerical)), use_container_width=True)
        elif chart_type == "Histogram" and profile.numerical:
            st.plotly_chart(make_histogram(frame, st.selectbox("Numeric column", profile.numerical)), use_container_width=True)
        elif chart_type == "Scatter plot" and len(profile.numerical) >= 2:
            x_column, y_column = st.columns(2)
            x = x_column.selectbox("X axis", profile.numerical)
            y = y_column.selectbox("Y axis", [c for c in profile.numerical if c != x])
            color = st.selectbox("Color (optional)", ["None"] + profile.categorical)
            st.plotly_chart(make_scatter_chart(frame, x, y, None if color == "None" else color), use_container_width=True)
        elif chart_type == "Correlation heatmap" and len(profile.numerical) >= 2:
            st.plotly_chart(make_correlation_heatmap(frame, profile.numerical), use_container_width=True)
        else:
            st.info("This chart needs more suitable columns in the dataset.")
    except (KeyError, TypeError, ValueError) as error:
        st.error(f"Unable to render this chart: {error}")


initialize_state()
filtered_data = render_sidebar(st.session_state.data)
render_dashboard(filtered_data)

