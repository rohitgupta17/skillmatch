# CS410 final submission checklist

Deadline: Thursday, December 10, 2026 (Reading Day)

## Source code (45% of project)

- [ ] Public GitHub repository includes all final source files, requirements, tests and documentation.
- [ ] Real public dataset selected and processed; source, version, license and reproducible preparation steps documented.
- [ ] BM25 baseline and enhanced retrieval work on the same collection.
- [ ] Representative queries and real human relevance judgments saved, with results and limitations documented.
- [ ] Interactive search demo displays ranked jobs and matched skills.
- [ ] No credentials, prohibited dataset copies or virtual environment files committed.

## Documentation (20%)

- [ ] README includes installation, quick-start, example searches, dataset preparation, evaluation and troubleshooting.
- [ ] `docs/implementation.md` accurately explains final architecture, indexing, retrieval, ranking and evaluation.
- [ ] `docs/dataset.md` and `docs/evaluation.md` contain details.
- [ ] Team contributions recorded accurately; each member has made at least 20 hours of quality effort (course requirement).

## Tutorial presentation (10% completion)

Suggested 6–8 minute walkthrough:

1. Introduce the project, problem and team.
2. Open the public repository and explain how to install and run SkillMatch, including the included offline sample.
3. Explain the dataset source and preprocessing command for real data.
4. Demonstrate a natural-language query in baseline and enhanced mode; show ranked postings and matched skills.
5. Demonstrate a second query or edge case, and show how to run the evaluation command.
6. Explain BM25, the enhancements, actual evaluation results, limitations and contributions.
7. Point to the README and implementation documentation.

- [ ] Upload the recorded tutorial to Illinois Media Space and ensure instructors/graders can access it.

## Software testing (10%)

- [ ] Clone the public repository into a different directory and follow the README from scratch.
- [ ] Use the documented Python version and install requirements in a clean virtual environment.
- [ ] Run unit tests, CLI searches in both modes and sample evaluation.
- [ ] Launch the Streamlit app and test empty query, unrelated query, typical query, both modes, result count and expanded descriptions.
- [ ] Verify real-data preparation and searches, and run evaluation with the final queries and qrels.
- [ ] Confirm the sample works without downloading external data or entering credentials.

## TextData final submission

- [ ] Verify prior idea pitch, proposal and `#progress` report are submitted.
- [ ] Update the original proposal with the public GitHub repository URL.
- [ ] Add the Illinois Media Space tutorial URL.
- [ ] Check that both links are accessible to graders.
- [ ] Add `#report` only after both final submissions are complete. Retain existing hashtags.
