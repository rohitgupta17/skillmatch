# SkillMatch: An Intelligent Job Posting Search Engine

CS410 Final Project — Rohit Gupta, Ellie Fulkerson, Michael Solomon.

SkillMatch retrieves job postings from natural-language descriptions of a user's skills and interests. It compares a BM25 baseline against BM25 with lightweight query expansion and skill matching, evaluated on 5,000 real LinkedIn job postings.

## Quick start

Use Python 3.11 or 3.12 (recommended; also tested on 3.13). Open the repository folder in VS Code (or other editor) and use its integrated terminal.

```
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python search_cli.py "entry level Python ML engineer" --mode enhanced
python evaluate.py
python -m streamlit run app.py
```

On Windows PowerShell, activate with `.venv\Scripts\Activate.ps1`. If Streamlit is unavailable, all CLI commands and tests run using only Python's standard library. Press Ctrl+C to stop the browser app.

These commands work right after cloning, using the 18 fictional postings, six sample queries and illustrative qrels in `data/sample_*.csv`. The sample exists only to exercise the code; it is not real data and its metrics are not research results. The UI and CLI use `data/jobs.csv` if present (see Data below), otherwise the fictional sample. Evaluation defaults to the sample; pass real-data paths explicitly, as shown in Evaluation and results.

## Data

We use Arsh Koneru's [LinkedIn Job Postings (2023–2024)](https://www.kaggle.com/datasets/arshkon/linkedin-job-postings), Kaggle version 13, licensed CC BY-SA 4.0. It contains about 124,000 historical postings with titles and descriptions. The raw files (~500 MB) and the processed corpus are not committed; build them locally:

1.  Download the dataset from Kaggle and extract it so the main file is at `data/raw/postings.csv`.
2.  Build the corpus and try a search:

```
python prepare_data.py data/raw/postings.csv --output data/jobs.csv --limit 5000 --seed 42
python search_cli.py "SQL dashboard analyst" --mode baseline
python search_cli.py "SQL dashboard analyst" --mode enhanced
```

1.  Check that you built the same corpus as our experiments: `shasum -a 256 data/jobs.csv` should print `cd2a611bc1a32fd383ae566bcd27b1519767b44981d451d58539c8d2d8452ab4`.

The converter keeps postings with a title and description, removes duplicate job IDs, and samples 5,000 of the 123,842 valid postings with seed 42. The dataset's separate skills table was not joined because it contains only broad categories (e.g., "Information Technology," "Sales"); skills are detected from posting text instead. For other datasets, update `ALIASES` in `prepare_data.py`. See `docs/dataset.md` for the full schema mapping, cleaning counts, coverage and limitations. Keep the same dataset version, sample size, seed and stable job IDs, or the queries and judgments will not match.

## Retrieval

*   `skillmatch/data.py` loads and validates standardized job CSVs.
*   `skillmatch/text.py` tokenizes text, expands a small vocabulary of related terms, and detects known skill phrases (with aliases such as ML = machine learning and NLP = natural language processing).
*   `skillmatch/search.py` constructs an in-memory inverted index. Baseline uses BM25 with k1=1.5 and b=0.75. Enhanced ranking adds 0.35 times the BM25 score for expansion-only tokens, plus 0.5 per exact query skill also detected in a posting. Both methods use the same corpus and tokenization. Scores are ranking scores, not probabilities.
*   `app.py` provides the browser demonstration; `search_cli.py` is a terminal alternative.

The method does not enforce hard constraints such as location, seniority, or exclusions; it ranks lexical evidence. It does not use embeddings. To reduce drift, expansions that assumed a provider or framework ("cloud → aws/azure/gcp," "frontend → react") were removed before evaluation.

## Evaluation and results

Evaluation uses 21 test queries (`data/queries.csv`) and 356 graded relevance judgments (`data/qrels.csv`: 0 = irrelevant, 1 = partially relevant, 2 = highly relevant). Judgments cover the union of each method's top 15 results per query. Method changes were developed on separate dev queries (`data/dev_queries.csv`). After building `data/jobs.csv` as above, reproduce the results with:

```
python evaluate.py --data data/jobs.csv --queries data/queries.csv --qrels data/qrels.csv
```

| Method | Mean nDCG@10 | Mean Precision@10 | Judged coverage |
| --- | --- | --- | --- |
| BM25 | 0.739 | 0.852 | 100% |
| Enhanced BM25 | 0.758 | 0.857 | 100% |

The enhancement improved 4 queries (most on NLP and DevOps), slightly hurt 4, and left 13 unchanged, mostly queries whose words are not in its vocabulary. An improved version (v2) was also tried and tied with this one; it is kept on the `experiment/enhanced-v2` branch for reference. See `docs/evaluation.md` for the setup, per-query results, examples and limitations.

nDCG@10 uses graded relevance and the ideal ranking of judged documents; Precision@10 treats grades 1 and 2 as relevant. Unjudged results count as zero, and the script reports judgment coverage so incomplete pools are visible. Pooled evaluation does not establish exhaustive relevance across the corpus.

To judge new candidates (for example, after changing a method), generate a pool with `python evaluate.py --data data/jobs.csv --queries data/queries.csv --pool data/pool.csv`, label it, and copy only `query_id,job_id,relevance` into `data/qrels.csv`. Do not commit the pool since it contains copied posting text.

## Troubleshooting

*   `**FileNotFoundError: data/raw/postings.csv**`**:** the dataset is not extracted where the command expects it. Extract the Kaggle download so the file is at `data/raw/postings.csv`, or pass the actual path to `prepare_data.py`.
*   `**Cannot find title/description columns**`**:** the CSV uses different column names. Add them to `ALIASES` in `prepare_data.py`.
*   **Checksum doesn't match:** a different dataset version, a partially extracted file, or a changed seed or limit. Re-download version 13 and rerun the exact command above.
*   **Searches show "Fictional Company" results:** `data/jobs.csv` does not exist, so the sample is being used. Build it with the Data steps.
*   `**command not found: python**` **(macOS):** use `python3`, or activate the virtual environment first.

## Team workflow

See `docs/team_plan.md` for ownership, `docs/dataset.md` for dataset details, `docs/implementation.md` for how the software works, and `docs/evaluation.md` for the evaluation report. Work on feature branches, submit pull requests, and run tests before merging. Do not report the sample data's metrics as findings.

## Team contributions

*   **Rohit Gupta (coordinator):** built the initial framework (BM25 baseline, query expansion and skill matching, data preprocessing, evaluation framework, Streamlit interface, sample data and documentation), wrote the team plan and progress report, and coordinated submissions.
*   **Michael Solomon:** improved skill aliases and removed drift-prone query expansions, added the baseline regression test, wrote the development queries, froze the retrieval methods and generated the judging pool.
*   **Ellie Fulkerson:** selected, prepared and documented the dataset (`docs/dataset.md`); designed the 21 evaluation queries; judged all 356 query–posting pairs; wrote the evaluation report (`docs/evaluation.md`); ran and documented the v2 improvement experiment; updated this README.
