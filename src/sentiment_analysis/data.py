"""Loading, splitting and annotation-sheet export."""
from __future__ import annotations

from pathlib import Path

import pandas as pd

REQUIRED_COLUMNS = ["comment_id", "video_id", "text", "published_at", "like_count"]


def load_comments(path: str | Path) -> pd.DataFrame:
    """Load the comments CSV and check that the expected columns are present."""
    df = pd.read_csv(path)
    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        raise ValueError(f"{path} is missing required columns: {missing}")
    df["text"] = df["text"].fillna("").astype(str)
    return df


def split_validation(df: pd.DataFrame, n: int = 300, seed: int = 42):
    """Randomly sample ``n`` comments for human annotation.

    Returns ``(validation_df, main_df)``. Same behaviour as the notebook
    (``df.sample(n=min(300, len(df)), random_state=42)``).
    """
    validation = df.sample(n=min(n, len(df)), random_state=seed).copy()
    main = df.drop(validation.index).copy()
    return validation, main


def export_annotation_sheet(validation_df: pd.DataFrame, path: str | Path) -> Path:
    """Write the CSV annotators fill in (utf-8-sig so Excel shows Devanagari correctly)."""
    sheet = validation_df[["comment_id", "video_id", "text"]].copy()
    sheet["human_sentiment"] = ""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    sheet.to_csv(path, index=False, encoding="utf-8-sig")
    return path
