"""Command-line interface.

Examples
--------
Create the annotation sheet::

    python -m sentiment_analysis.cli split --input data/raw/youtube_comments.csv

Predict sentiment for every comment::

    python -m sentiment_analysis.cli predict --input data/raw/youtube_comments.csv

Evaluate model vs. human labels::

    python -m sentiment_analysis.cli evaluate --annotated data/annotated/annotated_dataset.csv
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd

from .data import export_annotation_sheet, load_comments, split_validation
from .evaluate import evaluate, plot_confusion_matrix, plot_prf
from .labels import clean_human_labels, find_unlabeled
from .predict import load_model, predict


def _split(a):
    df = load_comments(a.input)
    val, main = split_validation(df, n=a.n, seed=a.seed)
    out = export_annotation_sheet(val, a.output)
    print(f"Total {len(df)} | validation {len(val)} | main {len(main)}\nAnnotation sheet: {out}")


def _predict(a):
    df = load_comments(a.input)
    out = predict(df, load_model(device=a.device), batch_size=a.batch_size)
    Path(a.output).parent.mkdir(parents=True, exist_ok=True)
    out.to_csv(a.output, index=False, encoding="utf-8-sig")
    print(out["sentiment"].value_counts().to_string())
    print(f"Saved: {a.output}")


def _evaluate(a):
    df = clean_human_labels(pd.read_csv(a.annotated))
    bad = find_unlabeled(df)
    if len(bad):
        print(f"WARNING: {len(bad)} rows have no valid human label and are excluded:")
        print(bad[["comment_id"]].to_string(index=False))
        df = df.drop(bad.index)
    df["text"] = df["text"].fillna("").astype(str)
    df = predict(df, load_model(device=a.device), batch_size=a.batch_size)
    res = evaluate(df["human_sentiment"], df["sentiment"])
    out = Path(a.outdir)
    out.mkdir(parents=True, exist_ok=True)
    (out / "metrics.json").write_text(json.dumps(res, indent=2))
    plot_confusion_matrix(res["confusion_matrix"], out / "figures" / "confusion_matrix.png")
    plot_prf(res["report"], out / "figures" / "precision_recall_f1.png")
    print(f"n={res['n']}  accuracy={res['accuracy']:.3f}  macro-F1={res['macro_f1']:.3f}  "
          f"kappa={res['cohen_kappa']:.3f}  majority-baseline={res['majority_baseline']:.3f}")


def main(argv=None):
    p = argparse.ArgumentParser(prog="sentiment_analysis", description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("split", help="sample validation set + write annotation sheet")
    s.add_argument("--input", required=True)
    s.add_argument("--output", default="data/annotated/comments_to_annotate.csv")
    s.add_argument("--n", type=int, default=300)
    s.add_argument("--seed", type=int, default=42)
    s.set_defaults(func=_split)

    s = sub.add_parser("predict", help="run the model on all comments")
    s.add_argument("--input", required=True)
    s.add_argument("--output", default="data/processed/predictions.csv")
    s.add_argument("--device", type=int, default=-1, help="-1 = CPU, 0 = first GPU")
    s.add_argument("--batch-size", type=int, default=32)
    s.set_defaults(func=_predict)

    s = sub.add_parser("evaluate", help="compare model with human labels")
    s.add_argument("--annotated", required=True)
    s.add_argument("--outdir", default="results")
    s.add_argument("--device", type=int, default=-1)
    s.add_argument("--batch-size", type=int, default=32)
    s.set_defaults(func=_evaluate)

    a = p.parse_args(argv)
    a.func(a)


if __name__ == "__main__":
    main()
