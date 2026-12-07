"""Convert a downloaded CSV into the SkillMatch schema; no external libraries."""
import argparse
import csv
import random
import re
from pathlib import Path
from skillmatch.data import FIELDS

ALIASES = {
    "job_id": ("job_id", "id", "posting_id", "job_link"),
    "title": ("title", "job_title", "position"),
    "company": ("company", "company_name", "employer"),
    "location": ("location", "job_location"),
    "description": ("description", "job_description", "job_summary", "summary"),
    "skills": ("skills", "job_skills", "skills_desc"),
    "qualifications": ("qualifications", "requirements"),
    "url": ("url", "job_posting_url", "job_link", "application_url"),
}


def clean(value):
    return re.sub(r"\s+", " ", value or "").strip()


def prepare(source, output, limit=5000, seed=42):
    if limit < 1:
        raise ValueError("Limit must be positive.")
    if Path(source).resolve() == Path(output).resolve():
        raise ValueError("Input and output must be different files.")
    rows, seen = [], set()
    with open(source, encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        columns = set(reader.fieldnames or [])
        mapping = {field: next((name for name in names if name in columns), None)
                   for field, names in ALIASES.items()}
        if not mapping["title"] or not mapping["description"]:
            raise ValueError("Cannot find title/description columns. Update ALIASES for your dataset.")
        for number, row in enumerate(reader, start=1):
            job = {field: clean(row.get(column)) if column else "" for field, column in mapping.items()}
            job["job_id"] = job["job_id"] or f"row-{number}"
            if not job["title"] or not job["description"] or job["job_id"] in seen:
                continue
            seen.add(job["job_id"])
            rows.append(job)
    if not rows:
        raise ValueError("No valid postings found.")
    total = len(rows)
    if total > limit:
        rows = random.Random(seed).sample(rows, limit)
    rows.sort(key=lambda job: job["job_id"])
    Path(output).parent.mkdir(parents=True, exist_ok=True)
    with open(output, "w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    print(f"Saved {len(rows)} of {total} valid unique-ID postings to {output}")
    return len(rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source")
    parser.add_argument("--output", default="data/jobs.csv")
    parser.add_argument("--limit", type=int, default=5000)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    prepare(args.source, args.output, args.limit, args.seed)
