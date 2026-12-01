import sys
from pathlib import Path

import pandas as pd

sys.path.append(str(Path(__file__).resolve().parent.parent / "src"))
from load_reviews import transform, validate


def make_raw():
    return pd.DataFrame({
        "Id": [1, 1, 2, 3],
        "ProductId": ["A", "A", "B", "C"],
        "UserId": ["u1", "u1", "u2", "u3"],
        "ProfileName": ["x", "x", None, "z"],
        "HelpfulnessNumerator": [0, 0, 1, 2],
        "HelpfulnessDenominator": [0, 0, 1, 2],
        "Score": [5, 5, 3, 1],
        "Time": [1303862400] * 4,
        "Summary": ["good", "good", "ok", "bad"],
        "Text": ["Great food", "Great food", "   ", "Terrible"],
    })


def test_removes_duplicates_and_empty_reviews():
    clean = transform(make_raw())
    assert clean["review_id"].is_unique
    assert len(clean) == 2  # duplicate id 1 and blank review id 2 removed


def test_converts_timestamp_to_date():
    clean = transform(make_raw())
    assert str(clean["reviewed_at"].iloc[0].year) == "2011"


def test_validate_passes_on_clean_data():
    validate(transform(make_raw()))