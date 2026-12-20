# Contributing

Thanks for your interest! This project analyses sensitive text, so please read [docs/ethics.md](docs/ethics.md) first.

## Setup
```bash
git clone https://github.com/YOUR-USERNAME/hindu-muslim-sentiment-analysis.git
cd hindu-muslim-sentiment-analysis
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt && pip install -e .
pre-commit install 2>/dev/null || true   # optional
```

## Workflow
1. Open an issue describing the bug or idea.
2. Branch from `main`: `git checkout -b feature/short-description`.
3. Make changes. Add or update tests in `tests/`.
4. Run `ruff check src tests` and `pytest -q`. Both must pass.
5. Strip notebook outputs only if you changed the notebook's code *and* explain why in the PR. (The committed notebook keeps outputs on purpose so results are visible on GitHub.)
6. Open a pull request using the template.

## Rules
- **Never commit raw comments, usernames or personal data.** `data/` is git-ignored for this reason.
- Keep commit messages in the imperative mood (`Add kappa to evaluate()`).
- Document new columns in `docs/data_dictionary.md` and new results in `docs/results.md`.
- Be respectful in issues and reviews, and avoid reproducing slurs beyond what is needed to describe a problem.
