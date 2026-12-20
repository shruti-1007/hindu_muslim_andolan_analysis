# Publishing this project on GitHub, step by step

## 1. Create the repository
1. github.com → **New repository**. Name: `hindu-muslim-sentiment-analysis`. Public or private. **Don't** tick "Add README/.gitignore/license" (they already exist here).
2. Copy the repo URL.

## 2. Replace placeholders
Search the project for `YOUR-USERNAME`, `YOUR NAME`, `YOUR-FIRST-NAME`, `YOUR-LAST-NAME` and `YOUR-EMAIL`, then replace them:
```bash
grep -rn "YOUR" --include="*.md" --include="*.cff" --include="LICENSE" .
```
Also fill every **TODO** in `docs/methodology.md`, `docs/annotation_guidelines.md` and `data/README.md`.

## 3. First push
```bash
cd hindu-muslim-sentiment-analysis
git init
git add .
git status                      # CHECK: no .csv files from data/ should be listed
git commit -m "Initial commit: notebook, package, tests, docs"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/hindu-muslim-sentiment-analysis.git
git push -u origin main
```
> Large files: GitHub rejects files > 100 MB. Don't commit model weights. If you must version data, use [Git LFS](https://git-lfs.com) or DVC. But see [ethics.md](ethics.md) first.

## 4. Adding your annotated files later
The `.gitignore` deliberately blocks data CSVs. Two options:

**Keep private (recommended for raw text):** keep them in `data/annotated/` locally; they never get committed.

**Publish IDs + labels only:**
```bash
python - <<'PY'
import pandas as pd
df = pd.read_csv("data/annotated/annotated_dataset.csv")
df[["comment_id", "video_id", "human_sentiment"]].to_csv("data/sample/annotations_ids_only.csv", index=False)
PY
git add data/sample/annotations_ids_only.csv
git commit -m "Add annotation labels (IDs only, no comment text)"
git push
```
(`data/sample/*.csv` is un-ignored in `.gitignore`.)

## 5. Updating the notebook from Colab
In Colab: **File → Save a copy in GitHub**, pick the repo, path `notebooks/hindu_muslim_sentiment_analysis.ipynb`. If GitHub then shows *"Invalid Notebook / state key missing in metadata.widgets"*, remove widget state:
```bash
python - <<'PY'
import json
p = "notebooks/hindu_muslim_sentiment_analysis.ipynb"
nb = json.load(open(p)); nb["metadata"].pop("widgets", None)
json.dump(nb, open(p, "w"), indent=1, ensure_ascii=False)
PY
```
(Already done for the copy in this repo.)

## 6. Turn on the extras
- **Actions:** the CI workflow runs on every push (tab *Actions*). Fix the badge URL in the README.
- **Topics:** repo ⚙ About → add `nlp`, `sentiment-analysis`, `xlm-roberta`, `multilingual`, `nepal`, `youtube`.
- **Description:** "Sentiment analysis + human validation of multilingual YouTube comments."
- **Branch protection:** Settings → Branches → require CI to pass before merging.
- **Releases:** `git tag v0.1.0 && git push --tags`, then *Releases → Draft a new release*.
- **Citation:** GitHub reads `CITATION.cff` and shows a **Cite this repository** button.
- **GitHub Pages (optional):** Settings → Pages → deploy from `/docs` for a docs site.

## 7. Day-to-day workflow
```bash
git checkout -b feature/add-second-annotator
# ... work ...
ruff check src tests && pytest -q
git add -A && git commit -m "Add inter-annotator agreement"
git push -u origin feature/add-second-annotator   # then open a Pull Request
```

## 8. Checklist before making it public
- [ ] No raw comments, usernames or personal data in any commit (`git log -p | grep -i "comment_id"` as a spot check)
- [ ] Placeholders and TODOs filled in
- [ ] Notebook renders on GitHub
- [ ] README numbers match `results/metrics.json`
- [ ] LICENSE has your real name
