import pandas as pd

from modules.analytics.data_processing import detect_column_types
from modules.analytics.insights import generate_insights


def test_insights_use_actual_values() -> None:
    frame = pd.DataFrame({"category": ["A", "A", "B"], "value": [10, 20, 30]})
    insights = generate_insights(frame, detect_column_types(frame))
    assert any("3 rows" in insight for insight in insights)
    assert any("'A' is the most frequent" in insight for insight in insights)
    assert any("10.00" in insight and "30.00" in insight for insight in insights)


def test_empty_filtered_frame_has_helpful_message() -> None:
    insights = generate_insights(pd.DataFrame(columns=["value"]))
    assert insights == ["No rows match the current filters. Adjust the filters to generate insights."]

