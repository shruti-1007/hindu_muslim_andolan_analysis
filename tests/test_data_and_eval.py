import pandas as pd
import pytest

from sentiment_analysis.data import export_annotation_sheet, load_comments, split_validation
from sentiment_analysis.evaluate import evaluate
from sentiment_analysis.predict import predict


def _df(n=20):
    return pd.DataFrame({"comment_id": range(n), "video_id": "v", "text": ["t"] * n,
                         "published_at": "2024-01-01", "like_count": 0})


def test_split_is_disjoint_and_reproducible():
    df = _df(50)
    v1, m1 = split_validation(df, n=10, seed=42)
    v2, _ = split_validation(df, n=10, seed=42)
    assert len(v1) == 10 and len(m1) == 40
    assert set(v1.comment_id).isdisjoint(m1.comment_id)
    assert v1.comment_id.tolist() == v2.comment_id.tolist()


def test_split_caps_at_dataset_size():
    v, m = split_validation(_df(5), n=300)
    assert len(v) == 5 and len(m) == 0


def test_annotation_sheet(tmp_path):
    v, _ = split_validation(_df(5), n=5)
    p = export_annotation_sheet(v, tmp_path / "a.csv")
    sheet = pd.read_csv(p)
    assert list(sheet.columns) == ["comment_id", "video_id", "text", "human_sentiment"]


def test_load_comments_validates_columns(tmp_path):
    p = tmp_path / "bad.csv"
    pd.DataFrame({"text": ["x"]}).to_csv(p, index=False)
    with pytest.raises(ValueError):
        load_comments(p)


def test_sample_file_loads():
    assert len(load_comments("data/sample/sample_comments.csv")) == 5


def test_evaluate_reproduces_notebook_numbers():
    """Rebuild y_true/y_pred from the notebook's confusion matrix and check the metrics."""
    cm = {("positive", "positive"): 23, ("positive", "neutral"): 5, ("positive", "negative"): 9,
          ("neutral", "positive"): 35, ("neutral", "neutral"): 17, ("neutral", "negative"): 32,
          ("negative", "positive"): 35, ("negative", "neutral"): 26, ("negative", "negative"): 118}
    y_true, y_pred = [], []
    for (t, p), c in cm.items():
        y_true += [t] * c
        y_pred += [p] * c
    r = evaluate(y_true, y_pred)
    assert r["n"] == 300
    assert r["accuracy"] == pytest.approx(0.5267, abs=1e-4)
    assert r["macro_f1"] == pytest.approx(0.44, abs=0.005)
    assert r["majority_baseline"] == pytest.approx(0.5967, abs=1e-4)
    assert r["cohen_kappa"] == pytest.approx(0.212, abs=0.001)
    assert r["report"]["positive"]["precision"] == pytest.approx(0.25, abs=0.005)


def test_predict_adds_columns_with_fake_model():
    fake = lambda texts, **kw: [{"label": "NEGATIVE", "score": 0.9} for _ in texts]
    out = predict(_df(3), fake)
    assert out["sentiment"].tolist() == ["negative"] * 3
    assert out["sentiment_score"].tolist() == [0.9] * 3
