# Hindu–Muslim Sentiment Analysis of Nepal-related YouTube Comments

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/YOUR-USERNAME/hindu-muslim-sentiment-analysis/blob/main/notebooks/hindu_muslim_sentiment_analysis.ipynb)
[![CI](https://github.com/YOUR-USERNAME/hindu-muslim-sentiment-analysis/actions/workflows/ci.yml/badge.svg)](https://github.com/YOUR-USERNAME/hindu-muslim-sentiment-analysis/actions)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
![Python](https://img.shields.io/badge/python-3.10%2B-blue)

Sentiment analysis of **935 multilingual YouTube comments** (English, Hindi and Nepali in Devanagari and Roman script, Telugu, and code-mixed text) posted under videos about Hindu–Muslim issues in Nepal.
A pre-trained model, [`cardiffnlp/twitter-xlm-roberta-base-sentiment`](https://huggingface.co/cardiffnlp/twitter-xlm-roberta-base-sentiment), labels each comment as *positive*, *neutral* or *negative*. Its output is then **validated against 300 human-annotated comments**.

> **Headline finding:** the off-the-shelf model reaches only **52.7 % accuracy** (macro-F1 0.44, Cohen's κ 0.21) on this domain. That is *below* the 59.7 % you would get by always guessing "negative". Details and likely reasons are in [docs/results.md](docs/results.md). Treat the model's labels on the unannotated 635 comments as **unreliable**, especially for *positive* and *neutral*.

---

## Contents
- [Why this project](#why-this-project)
- [Pipeline](#pipeline)
- [Results](#results)
- [Repository structure](#repository-structure)
- [Quick start](#quick-start)
- [Annotating data](#annotating-data)
- [Documentation](#documentation)
- [Limitations and ethics](#limitations-and-ethics)
- [Roadmap](#roadmap)
- [Contributing, license, citation](#contributing-license-citation)

## Why this project
Online discussion of religious communities is often polarised, multilingual and code-mixed. Standard sentiment tools are trained on English product reviews or tweets, so it is unclear whether they work on this kind of text. This project measures that directly: it runs a multilingual model, then checks it against careful human labels instead of assuming it works.

## Pipeline

```
youtube_comments.csv (935)
        │
        ├── random sample, seed=42 ──► validation set (300) ──► human annotation ──► annotated_dataset.csv
        │                                      │                                            │
        └── remaining (635) = main set         └──────── model predictions ─────────────────┤
                    │                                                                       ▼
                    ▼                                                          accuracy · P/R/F1 · κ · confusion matrix
          model predictions (sentiment, confidence)
                    │
                    ▼
         merge with validation set ► final_df (935) ► distribution plots, per-video view, examples
```

| Step | Notebook section | Module |
|---|---|---|
| Load data | Data Loading | `sentiment_analysis.data.load_comments` |
| Split + export annotation sheet | Data Splitting and Annotation | `data.split_validation`, `data.export_annotation_sheet` |
| Clean human labels | Evaluation | `labels.clean_human_labels` |
| Run model | Model Initialization / Prediction | `predict.load_model`, `predict.predict` |
| Evaluate | Evaluation | `evaluate.evaluate`, `plot_confusion_matrix`, `plot_prf` |

## Results

Evaluation on the 300 human-annotated comments (human label = ground truth):

| Class | Precision | Recall | F1 | Support |
|---|---|---|---|---|
| Positive | 0.25 | 0.62 | 0.35 | 37 |
| Neutral | 0.35 | 0.20 | 0.26 | 84 |
| Negative | 0.74 | 0.66 | 0.70 | 179 |
| **Accuracy** | | | **0.527** | 300 |
| Macro avg | 0.45 | 0.49 | 0.44 | 300 |

Cohen's κ (model vs. human) = **0.21**; majority-class baseline = **0.597**.

<p align="center">
  <img src="results/figures/confusion_matrix.png" width="46%" alt="Confusion matrix">
  <img src="results/figures/precision_recall_f1.png" width="52%" alt="Precision, recall and F1 by class">
</p>

Main pattern: the model over-predicts *positive* (93 predicted vs. 37 human-labelled). Of the 93, only 23 are correct; 35 are human-labelled *neutral* and 35 *negative*. See [docs/results.md](docs/results.md) for the full discussion.

![Sentiment distribution](results/figures/sentiment_distribution.png)

## Repository structure

```
.
├── notebooks/
│   └── hindu_muslim_sentiment_analysis.ipynb   # original Colab workflow, with outputs
├── src/sentiment_analysis/                     # the notebook logic as an installable package
│   ├── data.py  labels.py  predict.py  evaluate.py  cli.py
├── tests/                                      # pytest suite (no model download needed)
├── data/
│   ├── raw/        # youtube_comments.csv goes here (git-ignored)
│   ├── annotated/  # comments_to_annotate.csv / annotated_dataset.csv (git-ignored)
│   ├── processed/  # predictions (git-ignored)
│   └── sample/     # tiny synthetic example that IS committed
├── results/        # metrics.json + figures
├── docs/           # methodology, data dictionary, annotation guidelines, results, ethics, annotated notebook
├── .github/        # CI workflow, issue templates
├── README.md · LICENSE · CITATION.cff · CHANGELOG.md · CONTRIBUTING.md
└── requirements.txt · requirements-dev.txt · pyproject.toml
```

## Quick start

### Option A: Google Colab (no setup)
Click the **Open in Colab** badge, run the first cell, and upload `youtube_comments.csv` when prompted.

### Option B: local

```bash
git clone https://github.com/YOUR-USERNAME/hindu-muslim-sentiment-analysis.git
cd hindu-muslim-sentiment-analysis
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -r requirements.txt
pip install -e .                                      # makes `sentiment_analysis` importable

# 1. put your data in data/raw/youtube_comments.csv  (see data/README.md for the format)

# 2. create the annotation sheet (300 random comments, seed 42)
python -m sentiment_analysis.cli split --input data/raw/youtube_comments.csv

# 3. annotate data/annotated/comments_to_annotate.csv  -> save as data/annotated/annotated_dataset.csv
#    (follow docs/annotation_guidelines.md)

# 4. evaluate the model against your labels
python -m sentiment_analysis.cli evaluate --annotated data/annotated/annotated_dataset.csv

# 5. label every comment
python -m sentiment_analysis.cli predict --input data/raw/youtube_comments.csv
```

Use `--device 0` to run on a GPU. The first run downloads the model (~1 GB).

### Run the tests
```bash
pip install -r requirements-dev.txt
pytest -q
```

## Annotating data
Human labels are the ground truth for the whole evaluation, so they matter more than the model. The workflow and rules for the three labels, including how to handle sarcasm, religious slogans, code-mixed text and hate speech, are in [docs/annotation_guidelines.md](docs/annotation_guidelines.md). Annotated files follow the schema in [docs/data_dictionary.md](docs/data_dictionary.md).

## Documentation

| Document | What's in it |
|---|---|
| [docs/methodology.md](docs/methodology.md) | Data, model, split, metrics, design choices |
| [docs/data_dictionary.md](docs/data_dictionary.md) | Every column of every file |
| [docs/annotation_guidelines.md](docs/annotation_guidelines.md) | How to label comments consistently |
| [docs/results.md](docs/results.md) | Full results, error analysis, caveats |
| [docs/annotated_notebook.md](docs/annotated_notebook.md) | Cell-by-cell walkthrough of the notebook |
| [docs/ethics.md](docs/ethics.md) | Sensitive content, privacy, responsible use |
| [docs/github_setup.md](docs/github_setup.md) | Publishing this repo to GitHub step by step |

## Limitations and ethics
- The model was trained on **tweets**, not on this domain. It measures *tone/polarity*, not *stance*, and not *hate speech*. Comments praising one community and attacking another can be labelled "positive".
- The dataset contains **hateful and violent language**, quoted only where necessary. Raw comments are **not** published in this repository; see [docs/ethics.md](docs/ethics.md) and [data/README.md](data/README.md).
- 300 annotated comments is a small sample and the number of annotators is documented in [docs/methodology.md](docs/methodology.md) (fill in if unspecified).
- Results describe commenters on six videos. They say nothing about Nepal's population or any religious community.

## Roadmap
- [ ] Second annotator and inter-annotator agreement (Cohen's κ between humans)
- [ ] Add a hate-speech / stance label alongside sentiment
- [ ] Fine-tune XLM-R on the annotated set (with cross-validation) and compare to the baseline
- [ ] Compare other multilingual models (e.g. MuRIL, IndicBERT, mDeBERTa)
- [ ] Language-ID column and per-language error analysis
- [ ] Time-series view using `published_at`

## Contributing, license, citation
Contributions are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md). Released under the [MIT License](LICENSE). To cite, use the "Cite this repository" button on GitHub (powered by [CITATION.cff](CITATION.cff)).
