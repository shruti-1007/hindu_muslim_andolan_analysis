"""Cleaning of human-annotated sentiment labels.

The raw annotation file contained stray whitespace, capitalisation differences,
trailing semicolons and one typo ("postive"). The notebook fixes these inline;
this module makes the same fixes reusable and testable.
"""
from __future__ import annotations

import pandas as pd

from . import LABELS

# Known annotation typos -> canonical label.
TYPO_MAP = {
    "postive": "positive",
    "positive;": "positive",
    "negative;": "negative",
    "neutral;": "neutral",
}


def normalize_label(value) -> str | None:
    """Return a canonical label (positive/neutral/negative) or None if missing/invalid."""
    if value is None or (isinstance(value, float) and pd.isna(value)):
        return None
    cleaned = str(value).strip().lower().rstrip(";").strip()
    cleaned = TYPO_MAP.get(cleaned, cleaned)
    return cleaned if cleaned in LABELS else None


def clean_human_labels(df: pd.DataFrame, column: str = "human_sentiment") -> pd.DataFrame:
    """Return a copy of ``df`` with ``column`` normalised.

    Rows whose label is missing or not one of ``LABELS`` get ``None`` so they can be
    reported (see :func:`find_unlabeled`) rather than silently dropped.
    """
    out = df.copy()
    out[column] = out[column].map(normalize_label)
    return out


def find_unlabeled(df: pd.DataFrame, column: str = "human_sentiment") -> pd.DataFrame:
    """Rows that still have no valid label — fix these in the annotation file."""
    return df[df[column].isna()]
