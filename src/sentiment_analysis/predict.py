"""Run the pre-trained multilingual sentiment model."""
from __future__ import annotations

import pandas as pd

from . import MODEL_NAME


def load_model(device: int = -1, model_name: str = MODEL_NAME):
    """Create a Hugging Face text-classification pipeline.

    ``device=-1`` runs on CPU; pass ``0`` to use the first GPU.
    """
    from transformers import pipeline  # imported lazily so tests don't need the model

    return pipeline("text-classification", model=model_name, device=device)


def predict(
    df: pd.DataFrame,
    model,
    text_col: str = "text",
    batch_size: int = 32,
    max_length: int = 512,
) -> pd.DataFrame:
    """Add ``sentiment`` (label) and ``sentiment_score`` (model confidence) columns.

    Note: ``sentiment_score`` is the model's confidence in the predicted label,
    NOT a polarity score. Averaging it does not tell you whether a group of
    comments is more positive or negative.
    """
    texts = df[text_col].fillna("").astype(str).tolist()
    results = model(texts, batch_size=batch_size, truncation=True, max_length=max_length)
    out = df.copy()
    out["sentiment"] = [r["label"].lower() for r in results]
    out["sentiment_score"] = [r["score"] for r in results]
    return out
