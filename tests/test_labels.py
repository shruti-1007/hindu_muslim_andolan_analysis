import pandas as pd
import pytest

from sentiment_analysis.labels import clean_human_labels, find_unlabeled, normalize_label


@pytest.mark.parametrize("raw,expected", [
    ("positive", "positive"), (" Negative ", "negative"), ("neutral;", "neutral"),
    ("postive", "positive"), ("NEUTRAL", "neutral"),
    ("", None), (None, None), (float("nan"), None), ("angry", None),
])
def test_normalize_label(raw, expected):
    assert normalize_label(raw) == expected


def test_clean_and_find_unlabeled():
    df = pd.DataFrame({"comment_id": ["a", "b", "c"],
                       "human_sentiment": [" Positive", "", "postive"]})
    out = clean_human_labels(df)
    assert out["human_sentiment"].iloc[[0, 2]].tolist() == ["positive", "positive"]
    assert out["human_sentiment"].isna().tolist() == [False, True, False]
    assert find_unlabeled(out)["comment_id"].tolist() == ["b"]
