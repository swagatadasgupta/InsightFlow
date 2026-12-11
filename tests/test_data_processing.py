import pandas as pd
import pytest

from modules.analytics.data_processing import apply_filters, descriptive_statistics, detect_column_types, load_csv, quality_report


def sample_frame() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "date": ["2025-01-01", "2025-01-02", "2025-01-02"],
            "category": ["A", "B", "B"],
            "value": [1.0, 2.0, None],
        }
    )


def test_detects_column_roles() -> None:
    profile = detect_column_types(sample_frame())
    assert profile.numerical == ["value"]
    assert profile.categorical == ["category"]
    assert profile.date == ["date"]


def test_quality_report_counts_missing_and_duplicates() -> None:
    report = quality_report(sample_frame())
    assert report.row_count == 3
    assert report.missing_total == 1
    assert report.duplicate_count == 0


def test_apply_filters_supports_lists_and_ranges() -> None:
    frame = sample_frame().assign(value=[1.0, 2.0, 3.0])
    filtered = apply_filters(frame, {"category": ["B"], "value": (2.0, 3.0)})
    assert filtered["value"].tolist() == [2.0, 3.0]


def test_load_csv_rejects_empty_input() -> None:
    with pytest.raises(pd.errors.EmptyDataError):
        load_csv(b"")


def test_load_csv_rejects_header_only_input() -> None:
    with pytest.raises(ValueError, match="data rows"):
        load_csv(b"column_a,column_b\n")


def test_descriptive_statistics_supports_mixed_columns() -> None:
    statistics = descriptive_statistics(pd.DataFrame({"value": [1, 2], "category": ["A", "B"]}))
    assert statistics.loc["value", "mean"] == 1.5
    assert statistics.loc["category", "count"] == 2

