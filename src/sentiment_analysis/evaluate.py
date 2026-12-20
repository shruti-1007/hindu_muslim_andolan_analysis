"""Evaluation of model predictions against human labels."""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    cohen_kappa_score,
    confusion_matrix,
    f1_score,
)

from . import LABELS


def evaluate(y_true, y_pred) -> dict:
    """Return accuracy, macro-F1, Cohen's kappa, majority baseline and the confusion matrix."""
    y_true = pd.Series(y_true).astype(str)
    y_pred = pd.Series(y_pred).astype(str)
    return {
        "n": len(y_true),
        "accuracy": float(accuracy_score(y_true, y_pred)),
        "macro_f1": float(f1_score(y_true, y_pred, labels=LABELS, average="macro", zero_division=0)),
        "cohen_kappa": float(cohen_kappa_score(y_true, y_pred, labels=LABELS)),
        # Accuracy you'd get by always predicting the most common human label.
        "majority_baseline": float(y_true.value_counts(normalize=True).max()),
        "confusion_matrix": confusion_matrix(y_true, y_pred, labels=LABELS).tolist(),
        "report": classification_report(
            y_true, y_pred, labels=LABELS, zero_division=0, output_dict=True
        ),
    }


def plot_confusion_matrix(cm, path: str | Path | None = None):
    import matplotlib.pyplot as plt
    import seaborn as sns

    fig, ax = plt.subplots(figsize=(7, 6))
    sns.heatmap(np.array(cm), annot=True, fmt="d", cmap="Blues",
                xticklabels=LABELS, yticklabels=LABELS, ax=ax)
    ax.set_title("Confusion Matrix", fontsize=18, fontweight="bold")
    ax.set_xlabel("Predicted class")
    ax.set_ylabel("True class (human)")
    fig.tight_layout()
    if path:
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(path, dpi=150)
    return fig


def plot_prf(report: dict, path: str | Path | None = None):
    """Precision/recall/F1 bar chart built from the real classification report.

    (The original notebook hard-coded these values by hand; computing them
    from ``report`` keeps the chart in sync with the data.)
    """
    import matplotlib.pyplot as plt

    x = np.arange(len(LABELS))
    w = 0.28
    fig, ax = plt.subplots(figsize=(10, 5))
    for i, (metric, color) in enumerate(
        [("precision", "#252F70"), ("recall", "#EDA63B"), ("f1-score", "#42965F")]
    ):
        vals = [report[l][metric] for l in LABELS]
        bars = ax.bar(x + (i - 1) * w, vals, w, label=metric.title(), color=color)
        for b, v in zip(bars, vals):
            ax.text(b.get_x() + b.get_width() / 2, v + 0.015, f"{v:.2f}", ha="center", fontsize=9)
    ax.set_xticks(x, [l.title() for l in LABELS])
    ax.set_ylim(0, 0.9)
    ax.set_title("Precision / Recall / F1 by class")
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.08), ncol=3, frameon=False)
    fig.tight_layout()
    if path:
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(path, dpi=150)
    return fig
