# Data dictionary

## `youtube_comments.csv` (input)
| Column | Type | Description |
|---|---|---|
| `comment_id` | string | YouTube comment ID (e.g. `Ugy…AaABAg`). Unique per comment. |
| `video_id` | string | YouTube video ID the comment was posted under. 6 distinct videos in the study. |
| `text` | string | Comment text, as posted. Multilingual; may contain emoji and Roman-script Hindi/Nepali. |
| `published_at` | ISO-8601 datetime | When the comment was posted. |
| `like_count` | integer | Number of likes at collection time. |

## `comments_to_annotate.csv` (output of `split`, given to annotators)
| Column | Description |
|---|---|
| `comment_id`, `video_id`, `text` | As above. |
| `human_sentiment` | **Empty. Annotator fills in**: `positive`, `neutral` or `negative`. |

Saved as UTF-8 with BOM (`utf-8-sig`) so Excel displays Devanagari/Telugu correctly.

## `annotated_dataset.csv` (annotators' returned file)
Same columns as above, with `human_sentiment` filled. Cleaned by `labels.clean_human_labels` (lower-cases, strips spaces and `;`, fixes `postive`).

## Predictions (`predictions.csv`, `final_df`)
| Column | Description |
|---|---|
| `sentiment` | Model label: `positive` / `neutral` / `negative` (lower-case). |
| `sentiment_score` | **Model confidence** in its predicted label (0 to 1). *Not* a polarity score. |
| `human_sentiment` | Only in validation outputs; ground truth. |

## `results/metrics.json`
`n`, `accuracy`, `macro_f1`, `cohen_kappa`, `majority_baseline`, `confusion_matrix` (rows = human, columns = model, order `positive, neutral, negative`), and the full per-class `report`.

## Label definitions
See [annotation_guidelines.md](annotation_guidelines.md).
