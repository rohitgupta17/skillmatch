# SkillMatch implementation guide

This guide describes the implementation so far. We will update as we progress. 

## Purpose and design

SkillMatch ranks historical job postings for natural-language queries describing skills and desired roles. It compares an ordinary lexical BM25 baseline against a lightweight enhancement combining related search terms and matched skills.

## Data flow

1. `prepare_data.py` converts a source CSV to a standardized CSV. It maps known column aliases, normalizes whitespace, removes rows without a title or description and repeated job IDs, and samples valid postings with a fixed seed. Missing IDs are replaced with row-based IDs. Source-specific joins may require additional code.
2. `skillmatch/data.py` loads the standardized records, checks mandatory columns and unique IDs, and selects `data/jobs.csv` when present or `data/sample_jobs.csv` otherwise.
3. `skillmatch/text.py` lowercases and tokenizes text, removes a small list of stop words, detects known skill phrases using regular expressions, and expands recognized query phrases with related vocabulary.
4. `skillmatch/search.py` builds an in-memory inverted index once for a collection. It computes baseline and enhanced ranking scores and returns job records plus matched skills.
5. `search_cli.py` and `app.py` expose the same search engine through a terminal and a Streamlit interface respectively. The browser interface caches the engine based on the dataset path and modification time.
6. `evaluate.py` generates a pooled annotation CSV or computes retrieval metrics from human relevance judgments. See `docs/evaluation.md` for the experimental protocol and final results.

## Document representation and index

Each indexed document combines its title, description, listed skills, qualifications and location. Company and URL are display metadata. The engine stores `jobs[job_id]`, `postings[term][job_id]` (term frequency), `lengths[job_id]` (token count), and `skills[job_id]` (recognized skills). Average document length is calculated across the collection. Documents are indexed in memory, so no database or saved index is needed.

## Baseline ranking

For each distinct query token t with a nonempty postings list, BM25 adds the following contribution to each matching document d:

```
IDF(t) = ln(1 + (N - df(t) + 0.5) / (df(t) + 0.5))
BM25(t, d) = IDF(t) * tf(t,d) * (k1 + 1)
             / (tf(t,d) + k1 * (1 - b + b * len(d)/avgdl))
```

Here N is the number of indexed documents, df is document frequency, tf is term frequency, and avgdl is average document length. Default parameters are k1 = 1.5 and b = 0.75. The document score is the sum across distinct query terms. Terms absent from the index contribute nothing.

## Enhanced ranking

`expand_query` looks for recognized phrases in the query (e.g., ML, entry level, cloud). It tokenizes their related terms and removes terms already present in the original query. `extract_skills` recognizes phrases from a fixed vocabulary, including Python, SQL and machine learning.

```
score(d) = BM25(original query, d)
         + 0.35 * BM25(expansion-only tokens, d)
         + 0.50 * number of shared recognized skills
```

The candidate set is the union of original and expansion term matches. The skill boost applies only to candidates. Both methods use the same index. Scores are sorted descending, with job ID as a deterministic tie breaker. Empty queries and queries without matching candidates return no results. Scores are not probabilities.

The weights are initial heuristics; report the final weights if changed. Related words are not necessarily synonyms, and the implementation does not enforce hard constraints like location or seniority. The vocabulary is most suited to technical jobs; this is a limitation.

## Evaluation

The evaluator pools the top 15 documents from each method per query and hides their ranks and originating method. Annotators assign grades 0 (irrelevant), 1 (partially relevant), or 2 (highly relevant). Save query IDs, job IDs and relevance grades in a qrels CSV. See the README for commands.

nDCG@10 discounts graded relevance by position using gain `(2^grade - 1) / log2(rank + 1)` with one-based rank. It divides the observed DCG by the ideal DCG of the judged documents. Precision@10 counts grades 1 and 2 as relevant and divides by 10. Unjudged results count as zero; judged coverage is reported separately. 

## Tests and known limitations

Run `python -m unittest discover -s tests -v` from the repository root. The starter tests exercise preprocessing, tokenization, BM25, enhanced retrieval, metric calculation and pool/qrels handling. Run the Streamlit interface separately to verify the browser workflow. Record final test results after integration. The index is intended for classroom-sized corpora and is rebuilt when the dataset changes. No live posting availability checks, learned semantic embeddings or applicant screening are provided.

## References

- Robertson, S. and Zaragoza, H. (2009). The Probabilistic Relevance Framework: BM25 and Beyond. Foundations and Trends in Information Retrieval. https://doi.org/10.1561/1500000019
- Järvelin, K. and Kekäläinen, J. (2002). Cumulated gain-based evaluation of IR techniques. ACM Transactions on Information Systems. https://doi.org/10.1145/582415.582418
- Dataset attribution and license: complete in `docs/dataset.md`.
