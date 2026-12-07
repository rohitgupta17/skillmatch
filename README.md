# SkillMatch: An Intelligent Job Posting Search Engine

CS410 Final Project — Rohit Gupta, Ellie Fulkerson, Michael Solomon.

SkillMatch retrieves job postings from natural-language descriptions of a user's skills and interests. It compares a BM25 baseline against BM25 with lightweight query expansion and skill matching.

## Quick start

Use Python 3.11 or 3.12 (recommended). Open the repository folder in VS Code (or other editor) and use its integrated terminal.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python search_cli.py "entry level Python ML engineer" --mode enhanced
python evaluate.py
python -m streamlit run app.py
```

On Windows PowerShell, activate with `.venv\Scripts\Activate.ps1`. If Streamlit is unavailable, all CLI commands and tests run using only Python's standard library. Press Ctrl+C to stop the browser app.

The included 18 fictional postings, six sample queries and illustrative qrels exist only to exercise the code. They are not a real dataset or final research results. The UI and CLI use `data/jobs.csv` if present, otherwise the fictional sample. Evaluation defaults to the sample; pass real-data paths explicitly for final experiments.

## Data

A candidate is Arsh Koneru's [LinkedIn Job Postings (2023–2024)](https://www.kaggle.com/datasets/arshkon/linkedin-job-postings), which includes historical posting titles and descriptions. Confirm access, dataset version, license and any redistribution restrictions before use. Do not commit downloaded or processed posting text without permission. Record the actual source and preprocessing details in `docs/dataset.md`.

Download and extract the postings CSV into `data/raw/`. The exact filename may vary by dataset version. For example:

```bash
python prepare_data.py data/raw/postings.csv --output data/jobs.csv --limit 5000 --seed 42
python search_cli.py "SQL dashboard analyst" --mode baseline
python search_cli.py "SQL dashboard analyst" --mode enhanced
```

The converter supports common CSV column names. Update `ALIASES` for other source schemas. Separate skills/qualification tables require joining by job ID or extracting terms from descriptions. The starter does not implement that dataset-specific join. Keep the same dataset version, sample size, seed and stable job IDs across all experiments.

## Retrieval

- `skillmatch/data.py` loads and validates standardized job CSVs.
- `skillmatch/text.py` tokenizes text, expands a small vocabulary of related terms, and detects known skill phrases.
- `skillmatch/search.py` constructs an in-memory inverted index. Baseline uses BM25 with k1=1.5 and b=0.75. Enhanced ranking adds 0.35 times the BM25 score for expansion-only tokens, plus 0.5 per exact query skill also detected in a posting. These are just the initial heuristic weights. Both methods use the same corpus and tokenization. Scores are ranking (not a probability).
- `app.py` provides the browser demonstration; `search_cli.py` is a terminal alternative.

The current method does not enforce hard constraints such as location, seniority, or exclusions; it ranks lexical evidence. It does not use embeddings. Test query expansion for drift (e.g., cloud terms may return an unrelated role).

## Real-data evaluation

1. Create `data/queries.csv` with columns `query_id,query`, aiming for 15–20 diverse realistic queries. Keep development and final evaluation queries separate if adjusting weights or vocabulary based on results.
2. After fixing the retrieval methods, generate candidate postings from the union of each method's top 15 results:

```bash
python evaluate.py --data data/jobs.csv --queries data/queries.csv --pool data/pool.csv
```

3. Each team member labels an assigned subset of candidates. Use 0 = irrelevant, 1 = partially relevant, 2 = highly relevant. Review role, skills, experience and location constraints in the query. The pool excludes rankings and method labels. Adjudicate disagreements on a shared subset. If a query has no candidates, inspect it and document the issue; do not invent labels.
4. Copy only `query_id,job_id,relevance` into `data/qrels.csv`; don't commit the pool with copied posting text. Every pooled candidate should receive a judgment. Preserve final queries and qrels with the dataset version/seed. If either method changes, regenerate the pool under a new filename and judge newly retrieved candidates.
5. Run the comparison:

```bash
python evaluate.py --data data/jobs.csv --queries data/queries.csv --qrels data/qrels.csv
```

nDCG@10 uses graded relevance and the ideal ranking of judged documents; Precision@10 treats grades 1 and 2 as relevant. Unjudged results count as zero; the script reports judgment coverage of returned results so incomplete pools are visible. Report per-query and mean metrics, not just examples of improvement. Pooled evaluation has limitations and does not establish exhaustive relevance across the corpus.

## Team workflow

See `docs/team_plan.md` for proposed ownership, `docs/dataset.md` for dataset notes, and `docs/evaluation.md` for the final report outline. Work on feature branches, submit pull requests, and run tests before merging. Do not claim the starter's synthetic metrics as findings.
