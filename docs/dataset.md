# Dataset documentation

## Source

- **Dataset:** LinkedIn Job Postings (2023–2024), by Arsh Koneru (with additional postings scraped by Zoey Yu Zou)
- **URL:** https://www.kaggle.com/datasets/arshkon/linkedin-job-postings
- **Scraper code:** https://github.com/ArshKA/LinkedIn-Job-Scraper
- **Version:** Kaggle version 13 (556.5 MB download, 11 files)
- **Downloaded:** December 8, 2026
- **License:** CC BY-SA 4.0 (attribution required; derivatives must use the same license)

## Download steps

1. Sign in to Kaggle and click **Download** on the dataset page (or run `kaggle datasets download -d arshkon/linkedin-job-postings` with the Kaggle CLI).
2. Unzip the archive and move its contents into `data/raw/`, so the main file is at `data/raw/postings.csv`.
3. Verify the file: `shasum -a 256 data/raw/postings.csv` should print
   `de33f27c8d1b226014e0cede003404e9b0acb66db718671fda9b3e3538eca6ea`.

`data/raw/`, `data/jobs.csv`, `archive/` and `*.zip` are git-ignored. The raw files are ~500 MB, so we do not commit them; every team member and grader rebuilds the corpus with the command below.

## Files used

Only `postings.csv` (the main table) is used. The supplemental files (`companies/`, `jobs/benefits.csv`, `jobs/salaries.csv`, `jobs/job_industries.csv`, `jobs/job_skills.csv`, `mappings/`) are not joined.

`jobs/job_skills.csv` was considered for the `skills` field but not used: it tags each posting with broad LinkedIn skill *categories* (`skill_abr` → e.g. "Information Technology", "Sales", "Engineering") rather than concrete skills like Python or SQL. Those categories are too coarse for skill matching, so SkillMatch instead extracts concrete skills from the posting text with `extract_skills` in `skillmatch/text.py`.

## Schema mapping

`prepare_data.py` maps source columns to the SkillMatch schema via `ALIASES`; no code changes were needed for this dataset.

| SkillMatch field | Source col                                |
| -----------------| ----------------------------------------- |
| `job_id`         | `job_id`                                  | `https://www.linkedin.com/jobs/view/<job_id>`
| `title`          | `title`                                   |
| `company`        | `company_name`                            |
| `location`       | `location`                                |
| `description`    | `description`                             |
| `skills`         | `skills_desc` (free text; mostly empty)   | 
| `qualifications` | — (no matching column; left blank)        |
| `url`            | `job_posting_url`                         |
 
Salary, work type, experience level, remote flag, views/applies and timestamps are dropped. They are not used for ranking.

## Preprocessing

Command

```bash
python prepare_data.py data/raw/postings.csv --output data/jobs.csv --limit 5000 --seed 42
```

Steps in `prepare_data.py`:

1. Collapse all whitespace runs (including newlines) to single spaces and strip each field.
2. Drop rows with an empty title or description.
3. Drop rows whose `job_id` was already seen (keeps the first occurrence).
4. Randomly sample `--limit` postings with `random.Random(seed)`, then sort by `job_id`.

| Stage                        | Postings |
| ---------------------------- | -------- |
| Raw rows in `postings.csv`   | 123,849  |
| Dropped: missing description | 7        |
| Dropped: missing title       | 0        |
| Dropped: duplicate `job_id`  | 0        |
| Valid unique postings        | 123,842  |
| **Final sampled corpus (`data/jobs.csv`)** | **5,000** |

## Corpus coverage

The sample is not filtered by occupation, so it mirrors the full dataset: healthcare, sales, legal, trades, administrative and tech roles. About 900 of the 5,000 postings (~18%) have engineering, software, data or analyst-type titles. Counts of postings mentioning selected terms in the title or description:

| Term       | Postings |
| ---------- | -------- |
| python     | 200      |
| react      | 125      |
| c++        | 56       |
| tableau    | 56       |
| embedded   | 49       |
| kubernetes | 41       |

Only 92 of 5,000 postings have a non-empty `skills_desc`, so the `skills` field contributes little; skill matching relies mainly on descriptions.

## Limitations

- **Historical snapshot:** postings are from 2023–2024 and are no longer live; URLs may be dead.
- **Geographic bias:** almost entirely United States postings.
- **Platform bias:** reflects what employers chose to post on LinkedIn, not the whole labor market.
- **Sample size:** 5,000 of ~124K postings keeps the in-memory index fast, but niche queries may have only a few relevant postings.
- **Vocabulary mismatch:** the skill and expansion vocabulary in `skillmatch/text.py` is tech-focused, while most of the corpus is non-tech.
- **Noisy text:** descriptions sometimes have words run together where line breaks were removed by the scraper (e.g., "Job descriptionA leading…").
