"""Read a standardized CSV of job postings."""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SAMPLE = ROOT / "data" / "sample_jobs.csv"
REAL = ROOT / "data" / "jobs.csv"
FIELDS = ("job_id", "title", "company", "location", "description", "skills", "qualifications", "url")


def load_jobs(path):
    jobs = []
    seen = set()
    with open(path, encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        if not reader.fieldnames or not {"job_id", "title", "description"}.issubset(reader.fieldnames):
            raise ValueError("CSV must contain job_id, title and description columns.")
        for row in reader:
            job = {field: (row.get(field) or "").strip() for field in FIELDS}
            if not all(job[field] for field in ("job_id", "title", "description")):
                continue
            if job["job_id"] in seen:
                raise ValueError(f"Duplicate job ID: {job['job_id']}")
            seen.add(job["job_id"])
            jobs.append(job)
    if not jobs:
        raise ValueError("No valid jobs found.")
    return jobs


def default_path():
    return REAL if REAL.exists() else SAMPLE
