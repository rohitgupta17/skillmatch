# Evaluation report

## Research question
Does weighted query expansion and skill matching improve the relevance of ranked job postings over ordinary BM25?

## Experimental setup
- **Dataset:** LinkedIn Job Postings (2023–2024), Kaggle version 13. Read `docs/dataset.md`. For more info.
- **Corpus:** 5,000 postings randomly sampled (seed 42) from 123,842 valid postings, built with `python prepare_data.py data/raw/postings.csv --output data/jobs.csv --limit 5000 --seed 42`.
- **Queries:** 21 natural-language queries in `data/queries.csv`. Seventeen are technical roles, chosen so that some trigger query expansion (eg, "entry level," "internship," "NLP," "backend") and some do not. Four are non-technical roles (nursing, accounting, marketing, sales) to test areas outside the skill vocabulary. Queries were checked against the corpus beforehand so each has relevant postings.
- **Tuning vs. test queries:** method changes were developed on separate dev queries (`data/dev_queries.csv`) against the sample data. The 21 test queries were not used for tuning.
- **Pooling:** methods were frozen before pooling. For each query, the top 15 results from each method were combined, giving 330 unique query–posting pairs (`evaluate.py --pool`). A later experiment (v2, below) added 26 more pairs, for 356 in total. Ranks and method labels were hidden during judging.
- **Relevance rubric:** * 2 = it’s the right role and fits the query; 1 = its a related role or partial fit (eg. maybe it’s wrong about seniority or it’s an adjacent field); 0 = irrelevant/blank/its the wrong role even if the keywords match. Postings were judged on the role described, not the title alone.
- **Annotators:** all 356 pairs were judged by one annotator (Ellie Fulkerson).
- **Fixed parameters:** BM25 k1 = 1.5, b = 0.75. Enhanced = BM25(original query) + 0.35 × BM25(expansion-only terms) + 0.5 per recognized query skill also found in the posting. Before freezing, the expansions "cloud → aws/azure/gcp" and "frontend → react" were removed to reduce drift, and skill aliases (ml, nlp, amazon web services) were added.

## Results
Judgments: 356 (63 irrelevant, 179 partially relevant, 114 highly relevant). Every top-10 result from both methods was judged.

| Method | Mean nDCG@10 | Mean Precision@10 | Mean judged coverage |
| --- | --- | --- | --- |
| BM25 | 0.739 | 0.852 | 100% |
| Enhanced BM25 | 0.758 | 0.857 | 100% |

Enhanced ranking improved mean nDCG@10 by 0.019. The change is small and comes from a few queries: 4 improved, 4 got slightly worse, and 13 were unchanged. No significance test was run, and with 21 queries this difference should not be treated as conclusive.

| Query | Topic | BM25 nDCG@10 | Enhanced nDCG@10 | Change |
| --- | --- | --- | --- | --- |
| q01 | junior data analyst | 0.533 | 0.533 | 0.000 |
| q02 | ML engineer (PyTorch) | 0.938 | 0.928 | −0.010 |
| q03 | data scientist | 0.849 | 0.849 | 0.000 |
| q04 | NLP engineer | 0.586 | 0.792 | **+0.206** |
| q05 | software engineering internship | 0.418 | 0.475 | +0.057 |
| q06 | Java Spring Boot backend | 0.456 | 0.442 | −0.014 |
| q07 | React frontend | 0.890 | 0.884 | −0.006 |
| q08 | full stack JavaScript/Node.js | 0.780 | 0.780 | 0.000 |
| q09 | DevOps (AWS, Docker, Kubernetes) | 0.456 | 0.578 | **+0.122** |
| q10 | cybersecurity analyst | 0.892 | 0.892 | 0.000 |
| q11 | software engineer, AI agents/LLMs | 0.706 | 0.757 | +0.051 |
| q12 | entry level IT help desk | 0.862 | 0.862 | 0.000 |
| q13 | data engineer (Spark, SQL) | 0.784 | 0.781 | −0.003 |
| q14 | QA test automation | 0.840 | 0.840 | 0.000 |
| q15 | embedded firmware (C++) | 0.946 | 0.946 | 0.000 |
| q16 | mechanical engineer | 0.706 | 0.706 | 0.000 |
| q17 | registered nurse ICU | 0.782 | 0.782 | 0.000 |
| q18 | staff accountant | 0.811 | 0.811 | 0.000 |
| q19 | digital marketing coordinator | 0.838 | 0.838 | 0.000 |
| q20 | B2B SaaS sales | 0.855 | 0.855 | 0.000 |
| q21 | network engineer (Cisco) | 0.589 | 0.589 | 0.000 |

(Run `python evaluate.py --data data/jobs.csv --queries data/queries.csv --qrels data/qrels.csv`.)

**Example of improvement: q04 "NLP engineer working on language models."** Expansion added "natural language processing," and the skill boost rewarded postings mentioning it. Enhanced ranking moved "AI Engineer/Architect" and "AI Product Engineer" up and brought "Software Engineer, AI" (an LLM fine-tuning role) into the top 10. Baseline BM25 had four near-identical "Software Engineer/Developer" postings for annotating chatbot training data in its top 10, ranked there only because they repeat "software" and "AI". Enhanced ranking pushed two of them out of the top 10 and moved the other two down.

**Example of mixed results: q09 "DevOps engineer AWS cloud Docker Kubernetes CI/CD."** Enhanced ranking moved the only true DevOps posting ("Staff DevOps Engineer") from rank 3 to rank 2 and pushed down "Mainframe Developer," which explains the higher nDCG. But the expansion "aws → amazon web services" adds the separate words "web" and "services," so React, Drupal and Node.js web developer postings stay in the top 10 under both methods. Precision@10 stayed at 0.4 because the improvement came from reordering and not from finding new relevant postings.

**Example of deterioration: q06 "backend developer building REST APIs in Java and Spring Boot."** The skill boost gives the same +0.5 per matched skill (Java, Spring Boot) to any posting that mentions them, so it can't tell backend roles from full-stack ones. "Java Full Stack Developer" (partially relevant) moved above "Senior Java Engineer" (highly relevant), and an Application Security Engineer moved into the top 10.

**Why most queries didn't change:** 12 of the 21 queries trigger no expansion terms and 11 contain no recognized skills. Eight have neither (q10, q14, q16–q21), including all four non-technical queries, so their enhanced scores are identical to BM25.

### Attempted improvement (v2)
After the results above, a second version of the enhancement (v2) was tried. Unlike v1, its changes were chosen by looking at where the 21 test queries failed, so its scores on these queries are likely optimistic.

Changes (enhanced mode only; BM25 unchanged):
- **Drift fix:** removed "aws → amazon web services," and limited new expansions to distinctive single terms (tool names, abbreviations), since multi-word expansions are split into generic words like "web" and "services."
- **Broader vocabulary:** added synonyms and skills for areas with no coverage, such as LLMs/agents (llm, langchain, genai), DevOps (terraform, jenkins, k8s), security (siem, splunk), help desk (helpdesk), QA (sdet), data engineering (etl, airflow), networking (ccna), mechanical (cad, solidworks), nursing (rn, icu units), accounting (gaap, netsuite), marketing (seo, ppc, instagram) and sales (sdr, bdr).
- **Seniority:** if the query states a level ("junior," "entry level," "intern"), postings whose titles state the opposite level ("Senior," "Lead," "Principal," "Manager") had their score multiplied by 0.7. "Staff" was excluded because "Staff Accountant" is an entry-level title.

v2's top 15 results added 26 postings not in the original pool, which were judged with the same rubric before scoring.

The v2 code is on the `experiment/enhanced-v2` branch, not in the main branch. To reproduce its numbers, run `git checkout experiment/enhanced-v2`, then the same `evaluate.py` command with `data/qrels.csv`.

| Method | Mean nDCG@10 | Mean Precision@10 |
| --- | --- | --- |
| BM25 | 0.739 | 0.852 |
| Enhanced v1 (final) | 0.758 | 0.857 |
| Enhanced v2 (experiment) | 0.751 | 0.857 |

v2 beat v1 on 8 queries and lost on 8. The new vocabulary helped where queries previously got no help: q12 help desk (0.862 → 0.956), q04 NLP (0.792 → 0.864), q08 full stack (0.780 → 0.849), q16 mechanical (0.706 → 0.768) and q21 network (0.589 → 0.647). It hurt elsewhere:
- **q19 marketing (0.838 → 0.656):** "social media → instagram, tiktok" and "digital marketing → seo, ppc" rewarded tool-heavy marketing manager postings and pushed the only highly relevant posting, "Marketing Coordinator," from rank 1 to rank 10.
- **q09 DevOps (0.578 → 0.379):** the drift fix worked, but new tool expansions (jenkins, terraform, k8s) favored staffing-agency postings that list every tool (e.g., a Drupal developer), and "Staff DevOps Engineer" fell from rank 2 to 4.
- **q01 junior analyst (0.533 → 0.464):** the penalty demoted partially relevant senior analyst roles, but the corpus has few junior analyst postings to replace them, so irrelevant postings moved into the top 10 instead.

Because v2 did not beat v1 overall and was tuned on the test queries, v1 remains the shipped method. The v2 result suggests that more vocabulary helps only when expansions are specific to the role, and that seniority works better as a boost for matching levels than as a penalty for mismatched ones.

## Limitations and future work
- **Vocabulary coverage:** the expansion and skill lists cover only technical roles, so nursing, accounting, marketing and sales queries get no benefit. Terms newer than the data are also missing; for example, "agentic AI" appears in none of the 2023–2024 postings, and the vocabulary does not map it to "AI agents" or "LLM."
- **Ambiguous skills:** keyword matching ignores meaning. "Coder" matched a medical billing coder for the NLP query, "agents" matched an Oracle integration product feature, and "language" matched a finance job that requires Spanish or French fluency.
- **Expansion drift:** "internship → intern" pulls nontechnical/irrelevant internships for q05, and "aws → amazon web services" pulls in web developers for q09. Phrase-level matching instead of separate words would reduce this.
- **No hard filters:** seniority and job type are not enforced. "Junior data analyst" (q01) returns mostly senior and lead analyst roles; only 2 of its 18 pooled postings were judged highly relevant, and neither method ranks the plain "Data Analyst" posting in its top 10.
- **Unjudged documents:** coverage of the top 10 is 100%, but judgments exist only for the pooled top 15 of these two methods. Relevant postings that neither method retrieved are unknown, so scores are relative to the pool, not to the whole corpus.
- **Limited human judgments:** one annotator labeled all 356 pairs, so inter-annotator agreement couldn't be measured, and borderline calls are affected by one person's judgment.
- **No semantic embeddings:** the system matches words, not meaning, so it can't connect differently worded queries and postings unless the vocabulary lists them.

Is further work worth the complexity? The enhancement is cheap and helped most where the vocabulary covered the query's wording (q04, q09, q11), but the overall gain is small. The v2 experiment shows that simple vocabulary and seniority rules trade wins on some queries for losses on others, so further gains likely need either a much larger, role-specific vocabulary or semantic embeddings. Embeddings could address vocabulary gaps like q11 but would add dependencies and slower indexing, and would need their own evaluation on fresh queries.

## Final presentation
Problem and motivation; dataset and methods; system demo; experimental setup; results and limitations; team contributions. Follow the official course requirements.
