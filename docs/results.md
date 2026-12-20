# Results

Evaluation set: 300 human-annotated comments. Ground truth = `human_sentiment`.

## Summary
| Metric | Value |
|---|---|
| Accuracy | **0.527** |
| Macro-F1 | **0.44** |
| Weighted-F1 | 0.53 |
| Cohen's κ (human vs. model) | **0.21** (fair/slight agreement) |
| Majority-class baseline (always "negative") | **0.597** |

κ and the baseline were computed from the notebook's confusion matrix (see `tests/test_data_and_eval.py`). The notebook itself printed accuracy and the report only.

## Per class
| Class | Precision | Recall | F1 | Support |
|---|---|---|---|---|
| Positive | 0.25 | 0.62 | 0.35 | 37 |
| Neutral | 0.35 | 0.20 | 0.26 | 84 |
| Negative | 0.74 | 0.66 | 0.70 | 179 |

## Confusion matrix (rows = human, columns = model)
| | pred positive | pred neutral | pred negative | total |
|---|---|---|---|---|
| **human positive** | 23 | 5 | 9 | 37 |
| **human neutral** | 35 | 17 | 32 | 84 |
| **human negative** | 35 | 26 | 118 | 179 |
| total | 93 | 48 | 159 | 300 |

![Confusion matrix](../results/figures/confusion_matrix.png)
![P/R/F1](../results/figures/precision_recall_f1.png)

## Reading the numbers
1. **The model is worse than a constant guess.** Always predicting "negative" scores 59.7 % vs. the model's 52.7 %.
2. **Over-prediction of *positive*.** The model outputs 93 positives against 37 human positives. Only 23 of the 93 are right.
3. **Neutral is barely detected** (recall 0.20): 67 of 84 human-neutral comments (80 %) are called positive or negative.
4. **Negative is the best class** (F1 0.70) but 61 of 179 human-negative comments are labelled positive or neutral.

## Likely explanations (hypotheses, not tested)
- **Devotional/nationalist phrases read as positive.** In the notebook's example output, short slogans like "Jai Shree Ram" are labelled positive. A tone-based model scores the *words* as warm, whereas annotators judging the discourse may label the same comments differently. This is the polarity-versus-stance problem.
- **Code-mixed Roman-script Hindi/Nepali** is rare in tweet training data.
- **Hateful but politely phrased or ironic text** can look neutral or positive on the surface.
- **Short comments** carry little signal.

Confirming any of these needs error analysis on the 141 mistakes (e.g. tagging each by language and cause); see the roadmap.

## Per-video view (caution)
The notebook ranks videos by the mean of `sentiment_score`. That column is the model's **confidence**, not polarity, so a high mean means "the model was sure", not "the comments were positive". A better view is the **share of each label per video**. Also, with only 6 videos the "top 5" and "bottom 5" tables overlap.

## Uncertainty
With n = 300, the 95 % interval around 0.527 accuracy is roughly **0.47 – 0.58**. The 0.597 baseline sits just above that interval, so the safest wording is "no better than always guessing the majority class" rather than a precise gap.

## Notebook cell to fix
The precision/recall/F1 bar chart cell in the original notebook uses hand-typed values (`0.21/0.29/0.72`, `0.71/0.19/0.65`, `0.33/0.23/0.69`) that **do not match** the classification report in the same notebook (`0.25/0.35/0.74`, `0.62/0.20/0.66`, `0.35/0.26/0.70`). The chart in this repo (`results/figures/precision_recall_f1.png`) is regenerated from the real report by `evaluate.plot_prf`. Replace the hard-coded cell in the notebook with:

```python
from sentiment_analysis.evaluate import evaluate, plot_prf
res = evaluate(y_true, y_pred)
plot_prf(res["report"])
```
