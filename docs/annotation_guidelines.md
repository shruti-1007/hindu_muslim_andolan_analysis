# Annotation guidelines

> **Status: draft.** This describes a sensible, consistent protocol for the three-class scheme used in the notebook. **Edit it to match what you and your annotator(s) actually did**, and note any differences in [methodology.md](methodology.md). Rules written after the fact should be marked as such.

## Task
For each comment, assign **one** label to `human_sentiment`:

| Label | Use when the comment… |
|---|---|
| `positive` | expresses approval, support, hope, gratitude, solidarity or praise *as its overall tone* |
| `negative` | expresses hostility, anger, fear, contempt, blame, insult, or threatens or demeans a person or group |
| `neutral` | states a fact, asks a question, gives an instruction or has no clear emotional tone; or is unintelligible / off-topic |

Label the **overall tone of the comment as written**, not whether you agree with it.

## Workflow
1. Generate the sheet: `python -m sentiment_analysis.cli split --input data/raw/youtube_comments.csv`
2. Open `data/annotated/comments_to_annotate.csv` in a spreadsheet (Excel, LibreOffice, Google Sheets). Import as **UTF-8**.
3. Fill the `human_sentiment` column only. Do not edit other columns or re-order rows.
4. Use exactly `positive`, `neutral` or `negative`, lower-case, no punctuation.
5. Leave nothing blank. If unsure, pick the closest label and write the `comment_id` in your notes for review.
6. Save as `data/annotated/annotated_dataset.csv` (CSV UTF-8).
7. Run `evaluate`; it lists any rows with missing or invalid labels.

## Edge cases (decide once, apply consistently)
| Case | Suggested rule |
|---|---|
| **Sarcasm / irony** | Label the *intended* tone (usually negative). |
| **Religious slogans** (e.g. "Jai Shri Ram", "Allahu Akbar") | Alone, with no hostility, label `positive` or `neutral` (pick one rule and keep it). With attacks on another group, `negative`. |
| **Support for one group via attacks on another** | `negative`. Hostility toward a group outweighs the supportive framing. |
| **Calls for violence, slurs, dehumanising language** | `negative` always. |
| **Mixed tone** | Choose the dominant tone; if truly balanced, `neutral`. |
| **Statements of fact about politics/religion** | `neutral`, unless emotionally loaded. |
| **Questions** | `neutral`, unless clearly rhetorical and hostile. |
| **Only emoji** | Judge by the emoji's tone; ambiguous → `neutral`. |
| **Language you don't read** | Don't guess. Ask a reader of that language or mark for review. |
| **Spam / unrelated / gibberish** | `neutral`. |

## Quality control
- **Second annotator:** have a second person label at least 50 comments (ideally all 300) independently; report Cohen's κ between humans in `methodology.md`. Model-vs-human κ is only meaningful relative to human-vs-human κ.
- **Disagreements:** resolve by discussion; record how.
- **Annotator wellbeing:** the data contains hate speech. Take breaks, and let annotators opt out. See [ethics.md](ethics.md).

## Known issues from the first round
The first returned file contained 3 blank labels, one typo (`postive`), trailing semicolons, and mixed capitalisation/whitespace. The notebook patched the 3 blanks by hand and normalised the rest; `labels.py` now handles normalisation. **Blank labels should be fixed in the annotation file, not in code.**
