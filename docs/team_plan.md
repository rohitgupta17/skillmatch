# Proposed group responsibilities

## Ellie — Dataset and preprocessing (`feature/dataset`)
- Verify a public historical dataset and its license; download a fixed version.
- Adapt `prepare_data.py` and document the schema and any skills-table joins.
- Produce a reproducible corpus of roughly 5,000 postings (adjust if needed); provide preparation instructions, version, seed, size and file checksum in `docs/dataset.md`.
- Add realistic final queries in `data/queries.csv` with input from the group.
- Participate in real relevance judgments.

## Michael — Retrieval and evaluation (`feature/retrieval-evaluation`)
- Review BM25, keep it unchanged as baseline, and extend skill vocabulary and query expansion in `skillmatch/text.py` and `skillmatch/search.py`.
- Test query drift and ambiguous terms; if tuning, use development queries separately.
- Freeze methods before pooling final candidates; run and document evaluation in `docs/evaluation.md`.
- Participate in judgments and add regression tests for changes.

## Rohit — UI, integration and submission (`feature/demo-integration`)
- Verify Streamlit runs on a fresh clone and improve result presentation in `app.py`.
- Coordinate stable data version, query pool and manual relevance judgments.
- Review/merge pull requests, run all tests, update README with reproducible commands and final results.
- Coordinate presentation and submission links; verify official rubric.


