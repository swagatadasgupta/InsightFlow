from datetime import date
from pathlib import Path

from streamlit.testing.v1 import AppTest


def _rows_metric(app: AppTest) -> str:
    return next(metric.value for metric in app.metric if metric.label == "Rows")


APP_PATH = Path(__file__).parents[1] / "app.py"
SAMPLE_PATH = Path(__file__).parents[1] / "data" / "sample_data.csv"
WIDE_PATH = Path(__file__).parents[1] / "tests" / "fixtures" / "wide_dataset.csv"


def _uploaded_sample() -> AppTest:
    app = AppTest.from_file(APP_PATH).run()
    app.file_uploader[0].upload("sample.csv", SAMPLE_PATH.read_bytes(), "text/csv").run()
    return app


def test_initial_state_has_no_dataset() -> None:
    app = AppTest.from_file(APP_PATH).run()
    assert not app.metric
    assert any("Upload a valid CSV file" in element.value for element in app.info)


def test_removing_upload_returns_to_empty_state() -> None:
    app = _uploaded_sample()
    assert _rows_metric(app) == "12"

    app.file_uploader[0].clear().run()
    assert not app.metric
    assert any("Upload a valid CSV file" in element.value for element in app.info)
    assert not app.sidebar.multiselect


def test_data_tables_use_native_responsive_dimensions() -> None:
    source = APP_PATH.read_text(encoding="utf-8")
    assert 'width="stretch"' in source
    assert "height=420" in source
    assert "st.column_config.NumberColumn(" in source
    assert "width=200" in source
    assert "center_numeric=True" in source
    assert "st.dataframe(frame, use_container_width=True" not in source
    assert "st.dataframe(descriptive_statistics(frame), use_container_width=True" not in source


def test_wide_uploaded_csv_is_rendered_without_dropping_columns() -> None:
    app = AppTest.from_file(APP_PATH).run()
    app.file_uploader[0].upload("wide.csv", WIDE_PATH.read_bytes(), "text/csv").run()

    assert _rows_metric(app) == "2"
    assert len(app.dataframe) == 2
    assert "very_long_identifier_column_name" in app.dataframe[0].value.columns


def test_reset_clears_visible_filter_and_restores_rows() -> None:
    app = _uploaded_sample()

    app.sidebar.multiselect(key="filter_region").set_value(["North"]).run()
    assert _rows_metric(app) == "3"
    assert app.sidebar.multiselect(key="filter_region").value == ["North"]

    app.sidebar.button[0].click().run()
    assert _rows_metric(app) == "12"
    assert app.sidebar.multiselect(key="filter_region").value == []


def test_reset_restores_numeric_and_date_widget_ranges() -> None:
    app = _uploaded_sample()

    revenue = app.sidebar.slider(key="range_revenue")
    revenue.set_value((18_000.0, 22_000.0)).run()
    assert _rows_metric(app) == "4"
    app.sidebar.date_input(key="date_date").set_value((date(2025, 2, 1), date(2025, 5, 1))).run()
    assert _rows_metric(app) == "2"

    app.sidebar.button[0].click().run()
    assert _rows_metric(app) == "12"
    assert app.sidebar.slider(key="range_revenue").value == (12750.0, 28100.0)
    assert app.sidebar.date_input(key="date_date").value == (date(2025, 1, 1), date(2025, 6, 15))


def test_filtering_works_again_after_reset() -> None:
    app = _uploaded_sample()

    app.sidebar.multiselect(key="filter_region").set_value(["North"]).run()
    app.sidebar.button[0].click().run()
    app.sidebar.multiselect(key="filter_region").set_value(["South"]).run()

    assert _rows_metric(app) == "3"
    assert app.sidebar.multiselect(key="filter_region").value == ["South"]
