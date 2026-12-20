# Methodology

## 1. Data
- **Source:** public YouTube comments under 6 videos about Hindu–Muslim issues in Nepal (video IDs: `TMeZaIqkkRs`, `WmI08LsdRVI`, `WCijPfuAmVM`, `IvBAb0WqLEM`, `4jsQ4l2rGVQ`, `_GNGAxzSoSE`).
- **Size:** 935 comments. Languages include English, Hindi and Nepali (Devanagari and Roman script), Telugu and code-mixed text.
- **TODO (fill in):** collection method and date, whether replies are included, video titles/channels, selection criteria for the 6 videos. Add these to [../data/README.md](../data/README.md) too.

## 2. Train/validation split
No model is trained, so "validation" here means *the labelled evaluation set*.
- 300 comments sampled uniformly at random (`pandas.DataFrame.sample(n=300, random_state=42)`).
- The other 635 form the **main set** and are only labelled by the model.
- After evaluation, both sets are merged into `final_df` (935 rows) for analysis.
- Caveat: a uniform random sample is not stratified by video or sentiment.

## 3. Human annotation
- Each of the 300 comments received one label: positive / neutral / negative ([annotation_guidelines.md](annotation_guidelines.md)).
- **Annotators:** *TODO. State how many, their language competence, and whether any overlap exists.* Without a second annotator the reliability of the ground truth is unknown.
- Label cleaning: whitespace, case, trailing `;` and the typo `postive` were normalised; three blank labels were filled manually (`neutral`, `positive`, `neutral`).

Human label distribution (n=300): negative 179 (59.7 %), neutral 84 (28.0 %), positive 37 (12.3 %).

## 4. Model
- `cardiffnlp/twitter-xlm-roberta-base-sentiment` via the Hugging Face `pipeline("text-classification")`.
- XLM-RoBERTa base, further pre-trained on multilingual tweets and fine-tuned for 3-class sentiment (see the [model card](https://huggingface.co/cardiffnlp/twitter-xlm-roberta-base-sentiment) for training details). **It is used as-is; no fine-tuning is done here.**
- Inference settings: `truncation=True`, `max_length=512`, `batch_size=32`, CPU in the notebook (`device=-1`).
- Output: label + softmax confidence for the predicted label. Labels lower-cased to match the human scheme.

## 5. Metrics
| Metric | Why |
|---|---|
| Accuracy | Overall agreement; easy to read but dominated by the majority class |
| Precision / recall / F1 per class | Shows *where* the model fails |
| Macro-F1 | Treats the three classes equally despite imbalance |
| **Majority baseline** | Accuracy of always predicting the most frequent human label (59.7 %). Any useful model must beat this |
| **Cohen's κ** | Agreement beyond chance; accuracy can mislead on imbalanced data |
| Confusion matrix | Direction of errors |

## 6. Reproducibility
- Seed 42 for the split. Model weights are pinned only by name; note the `transformers` version (the notebook ran on 5.x in Colab) in your results.
- `pytest` verifies that the evaluation code reproduces the notebook's reported numbers from its confusion matrix.

## 7. Threats to validity
1. **Domain shift:** tweets → YouTube comments on religious conflict.
2. **Task mismatch:** sentiment ≠ stance ≠ hate speech.
3. **Ground truth:** single/unknown annotators; subjective labels.
4. **Sample size:** 300 comments gives wide confidence intervals (≈ ±5.6 pp on accuracy at 95 %).
5. **Selection:** six videos, comments from active commenters only.
