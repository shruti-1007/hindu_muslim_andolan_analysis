# Annotated notebook walkthrough

A guided tour of `notebooks/hindu_muslim_sentiment_analysis.ipynb`: what each block does, why, and what to watch for. Section names match the notebook headings.

---

## 0. Setup
```python
!pip install -U transformers huggingface_hub accelerate
from google.colab import files
import pandas as pd
uploaded = files.upload()
df = pd.read_csv("youtube_comments.csv")
```
- Installs the Hugging Face stack. `-U` upgrades to the latest versions, so results can change between runs. Pin versions in `requirements.txt` for reproducibility.
- `files.upload()` opens a browser file picker and only works in **Colab**. Locally, replace with `pd.read_csv("data/raw/youtube_comments.csv")`.
- Note: the notebook reads the CSV twice (cell 3 and again under *Data Loading*); the second read is redundant.

## 1. Data Loading
```python
df = pd.read_csv("youtube_comments.csv")
print("Total comments:", len(df))   # 935
```
Confirms the shape. Expected columns: `comment_id, video_id, text, published_at, like_count`.

## 2. Data Splitting and Annotation
```python
validation_df = df.sample(n=min(300, len(df)), random_state=42).copy()
main_df = df.drop(validation_df.index).copy()
```
- **Why:** you need human labels to know whether the model works. Labelling all 935 comments is expensive, so a random 300 serve as a test set.
- `random_state=42` makes the sample identical on every run. **Do not change it after annotating**, or your labels will no longer line up with the sample.
- `main_df` = the remaining 635; `validation_df` = 300. They never overlap (`drop` by index).

```python
annotation_df = validation_df[["comment_id", "video_id", "text"]].copy()
annotation_df["human_sentiment"] = ""
annotation_df.to_csv("comments_to_annotate.csv", index=False, encoding="utf-8-sig")
```
- Creates the sheet for annotators with an empty `human_sentiment` column. `utf-8-sig` writes a BOM so Excel shows Devanagari/Telugu correctly.
- Then `files.download(...)` → annotate offline → `files.upload()` the finished `annotated_dataset.csv` → `validation_labeled`.

## 3. Model Initialization
```python
sentiment_model = pipeline("text-classification",
                           model="cardiffnlp/twitter-xlm-roberta-base-sentiment",
                           device=-1)
```
- Downloads a multilingual XLM-RoBERTa model trained for 3-class sentiment.
- `device=-1` = CPU. Use `device=0` with a Colab GPU (the notebook metadata shows a GPU runtime was available) to speed inference.

## 4. Model Prediction
### 4a. Smoke test
Ten hand-written comments (English, Roman Hindi, Nepali, mixed) are classified and printed with confidence. A quick sanity check that the model runs and handles scripts other than Latin.

### 4b. Predictions on the annotated set
```python
predictions = sentiment_model(texts, batch_size=32, truncation=True, max_length=512)
validation_labeled["model_sentiment"] = [x["label"].lower() for x in predictions]
validation_labeled["model_score"]     = [x["score"] for x in predictions]
```
- `truncation=True, max_length=512` cuts very long comments instead of erroring.
- `.lower()` converts `Positive` → `positive` to match human labels.
- `model_score` is **confidence**, not polarity.

## 5. Evaluation
### 5a. Clean the human labels
1. `pip install scikit-learn`: needed for metrics.
2. Count missing labels → 3 were blank. The notebook lists them and fills them in by `comment_id`: two `neutral`, one `positive`. *(Better practice: fix in the CSV.)*
3. Normalise text:
   ```python
   .astype(str).str.strip().str.lower().replace({"postive": "positive", "positive;": "positive", ...})
   ```
   The raw labels had leading spaces (`" neutral"`), capital letters, `;` and the typo `postive`. Without this, the same label would count as several classes.
4. The printed counts after cleaning: negative 179, neutral 84, positive 37.

### 5b. Metrics
```python
accuracy_score(y_true, y_pred)                      # 0.5267
classification_report(y_true, y_pred, labels=[...]) # per-class P/R/F1
confusion_matrix(y_true, y_pred, labels=[...])
```
`y_true` = human labels, `y_pred` = model labels. `zero_division=0` avoids warnings if a class is never predicted. Results are in [results.md](results.md).

### 5c. Confusion-matrix heatmap
Seaborn heatmap, rows = true, columns = predicted. Diagonal = correct. `vmin=0, vmax=120` is fixed by hand, so adjust if your counts differ.

### 5d. Precision/recall/F1 bar chart ⚠
The values in this cell are **typed in by hand** and don't match the report above. Use `evaluate.plot_prf(report)` instead (see [results.md](results.md#notebook-cell-to-fix)).

## 6. Final Data Aggregation
```python
main_df["sentiment"] = [x["label"].lower() for x in results]      # model on 635
validation_for_analysis = validation_labeled.merge(validation_df[[...]], on=["comment_id","video_id"], how="left")
final_df = pd.concat([main_df, validation_for_analysis], ignore_index=True)
```
- Runs the model on the 635 main comments.
- Re-attaches `published_at` and `like_count` to the validation rows, renames `model_sentiment → sentiment`, drops `human_sentiment`, and concatenates → **935 rows with a model label each**.
- Note: for the 300 validation rows you also *have* human labels; analyses that need the best-available label should prefer them.

## 7. Visualization and Examples
- **Distribution bar chart:** count of model-labelled sentiments overall. Seaborn warns that `palette` without `hue` is deprecated; harmless, fixable with `hue="sentiment", legend=False`.
- **Per-video averages:** mean of `sentiment_score` per video. ⚠ This averages **confidence**, so it does not rank videos by positivity. Prefer `final_df.groupby("video_id")["sentiment"].value_counts(normalize=True)`.
- **Examples:** 5 random comments per label (`random_state=10`). Useful for spot checks, and read them critically: several "positive" examples are religious slogans (see results).

## 8. "Resources" section
The last markdown cell repeats the section descriptions. Safe to delete or replace with links to the model card and papers.

---

### Suggested improvements to the notebook
1. Replace the hard-coded P/R/F1 chart with code computed from the report.
2. Pin library versions; remove the duplicate CSV read.
3. Move hand-fixed labels into the annotation CSV.
4. Add per-video label shares and a per-language breakdown.
5. Add a short "Conclusions" cell linking to `docs/results.md`.
