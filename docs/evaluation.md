# Evaluation report outline (to complete)

## Research question
Does weighted query expansion and skill matching improve the relevance of ranked job postings over ordinary BM25?

## Experimental setup
Document dataset version, corpus size, sampling seed, query selection, relevance rubric, pool depth, annotators, overlap/adjudication, and fixed model parameters. Keep any tuning queries separate from final test queries.

## Results
Fill only after executing on real postings with human judgments.

| Method | Mean nDCG@10 | Mean Precision@10 | Mean judged coverage |
| --- | --- | --- | --- |
| BM25 | Pending | Pending | Pending |
| Enhanced BM25 | Pending | Pending | Pending |

Add per-query results, two examples showing improvement and/or deterioration, and a discussion of why the rankings changed. Report negative or unchanged results honestly. Do not assert improvement before measuring it.

## Limitations and future work
Discuss vocabulary coverage, ambiguous skills, expansion drift, unjudged documents, limited human judgments, and lack of hard filters or semantic embeddings. Explain whether further improvements are worth the complexity.

## Final presentation
Problem and motivation; dataset and methods; system demo; experimental setup; results and limitations; team contributions. Follow the official course requirements once confirmed.
