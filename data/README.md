# Data

**Raw comments are not stored in this repository.** `data/raw/`, `data/annotated/` and `data/processed/` are git-ignored. Reasons: YouTube's Terms of Service restrict redistributing content, commenters have not consented to republication, and many comments contain hateful content about a religious group (see [../docs/ethics.md](../docs/ethics.md)).

## What you need to supply
`data/raw/youtube_comments.csv` with these columns (details in [../docs/data_dictionary.md](../docs/data_dictionary.md)):

`comment_id, video_id, text, published_at, like_count`

The study data had **935 comments from 6 videos**.

## What's here
| Path | Committed? | Purpose |
|---|---|---|
| `sample/sample_comments.csv` | yes | 5 synthetic, harmless comments to test the code |
| `raw/` | no | your `youtube_comments.csv` |
| `annotated/` | no | `comments_to_annotate.csv` (output of `split`), `annotated_dataset.csv` (your finished labels) |
| `processed/` | no | model predictions |

## Sharing the data responsibly
If you want others to reproduce your results, share **comment IDs + video IDs + human labels** (no text) and let them re-download comment text via the YouTube Data API. Check the current YouTube API terms before doing so.

## Collecting comments (TODO: describe your method)
Document here: how comments were collected (YouTube Data API v3 `commentThreads.list`?), the collection date, whether replies were included, and how the 6 videos were chosen.
