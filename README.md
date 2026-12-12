# InsightFlow

**Interactive Data Analytics and Visualization Platform**

InsightFlow is a Streamlit application for exploring CSV datasets without writing code. It combines automated profiling, interactive filters, visual analysis, data-quality checks, and deterministic data-driven insights in one lightweight dashboard.

## Problem statement

CSV analysis often requires users to write repetitive code before they can understand the shape, quality, and patterns in their data. InsightFlow provides an approachable workflow for loading a CSV, checking its structure and quality, filtering records, visualizing relationships, and exporting a focused dataset.

## Objectives

- Make first-pass CSV analysis accessible to non-technical users.
- Separate reusable analytics logic from the Streamlit presentation layer.
- Generate insights only from calculations performed on the active dataset.
- Provide a maintainable foundation for future AI-assisted analysis capabilities.

## Key features

- CSV upload with validation and friendly error messages.
- Empty initial state with clear upload instructions; sample data is not loaded automatically.
- Synthetic sample dataset at [`data/insightflow_test_expenses.csv`](data/insightflow_test_expenses.csv).
- Automatic detection of numerical, categorical, and date-like columns.
- Dataset preview and descriptive statistics.
- Data-quality checks for missing values and duplicate records.
- Dynamic categorical, numerical-range, and date-range filters.
- Reset Filters behavior that clears visible widget state and restores full ranges.
- KPI cards for rows, columns, missing values, and duplicate rows.
- Interactive Plotly bar, line, histogram, scatter, and correlation-heatmap visualizations.
- Deterministic descriptive insights based on actual filtered-data calculations.
- Download of the filtered dataset as CSV.
- Responsive native dataframe tables with vertical scrolling and configured minimum column widths.

## Technology stack

- Python 3.11 or later (the development environment uses Python 3.12.10).
- Streamlit `>=1.40,<2` for the application UI and AppTest coverage.
- Pandas `>=2.2,<3` for loading, profiling, filtering, statistics, and calculations.
- Plotly `>=5.24,<7` for interactive charts.
- Pytest `>=8.3,<9` for automated tests.

No databases, external AI APIs, paid services, or secrets are required.

## Architecture

```text
InsightFlow/
├── app.py                              # Streamlit UI, session state, and page composition
├── data/
│   └── sample_data.csv                 # Synthetic demonstration dataset
├── modules/
│   └── analytics/
│       ├── data_processing.py          # Loading, detection, filtering, quality, statistics
│       ├── insights.py                 # Deterministic data-driven insight generation
│       └── visualizations.py            # Plotly chart factories
├── tests/
│   ├── test_data_processing.py         # Core data-processing tests
│   ├── test_insights.py                # Insight-generation tests
│   ├── test_app_filters.py             # Streamlit AppTest regression coverage
│   └── fixtures/wide_dataset.csv       # Wide-table UI test fixture
├── requirements.txt
├── .gitignore
└── README.md
```

The analytics package is intentionally independent of Streamlit wherever practical. `app.py` owns interaction and session state, while the analytics modules expose small typed functions and dataclasses that can support future connectors or AI-assisted insight providers.

## Installation and execution on Windows

From PowerShell in the repository root:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
streamlit run app.py
```

If Python 3.11 is not installed, use another supported interpreter, for example:

```powershell
py -3.12 -m venv .venv
```

Streamlit normally opens the dashboard at `http://localhost:8501`.

## Using the application

1. Start the app using the command above.
2. Upload a CSV from the **Data source** section in the sidebar.
3. Use the generated filter controls to narrow the active dataset.
4. Review KPIs, generated insights, the dataset preview, and descriptive statistics.
5. Open the visualization tab and choose a chart type and relevant columns.
6. Review missing values in the data-quality tab.
7. Download the filtered data with **Download filtered CSV**.

For a demonstration, upload [`data/sample_data.csv`](data/sample_data.csv). The wide-table fixture [`tests/fixtures/wide_dataset.csv`](tests/fixtures/wide_dataset.csv) can be used to check behavior with many columns and long values.

Removing the uploaded file returns the app to its empty welcome state. Invalid, empty, and header-only CSV files are rejected with a sidebar error.

## Running the automated tests

Activate the virtual environment, then run:

```powershell
pytest -q
```

The suite covers column detection, CSV validation, filtering, descriptive statistics, deterministic insights, Streamlit filter reset behavior, upload removal, wide CSV rendering, and repeated filtering after reset. Streamlit AppTest is used for application-level interaction tests.

## AI-assisted development methodology

InsightFlow was developed iteratively with Codex as an AI coding assistant and human review as the acceptance gate:

- Establish a small modular architecture before implementing the dashboard.
- Implement one capability at a time, keeping analytics functions independently testable.
- Use failing tests, runtime checks, and Streamlit AppTest to reproduce and debug defects.
- Add regression tests for state-management and compatibility issues as they are found.
- Validate the running application manually with sample and wide CSV files, including narrow browser layouts.
- Keep generated insights deterministic and grounded in Pandas calculations; no external AI service is used in this assignment.

## Known limitations

- Horizontal scrolling has been improved with native Streamlit table sizing and minimum column widths, but behavior can still vary across Streamlit releases and browser viewport/layout combinations. Dataset-preview horizontal scrolling remains a tracked limitation for some environments.
- Date detection is heuristic and classifies a non-numeric object column as date-like when at least 80% of non-null values parse as dates.
- Uploaded data is held for the current Streamlit session only; there is no persistence layer.
- CSV parsing currently relies on Pandas defaults and does not provide a schema editor or advanced encoding/delimiter controls.
- Generated insights are deterministic summaries, not natural-language reasoning from an external AI model.

## Potential future enhancements

- Add configurable delimiter, encoding, and schema/type controls.
- Add more robust date parsing and timezone-aware analysis.
- Add saved views, reusable filter presets, and richer exports.
- Add additional chart types and dashboard pages.
- Introduce optional AI-assisted explanations behind a well-defined provider interface.
- Add persistent storage and multi-user authentication when the product scope requires it.

