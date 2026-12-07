"""Search jobs from the terminal without installing UI dependencies."""
import argparse
from skillmatch.data import load_jobs, default_path
from skillmatch.search import SearchEngine
from skillmatch.text import expand_query


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("query")
    parser.add_argument("--data", default=default_path())
    parser.add_argument("--mode", choices=["baseline", "enhanced"], default="baseline")
    parser.add_argument("--top-k", type=int, default=10)
    args = parser.parse_args()
    engine = SearchEngine(load_jobs(args.data))
    print(f"Dataset: {args.data} ({len(engine.jobs)} jobs) | {args.mode}")
    if args.mode == "enhanced":
        print("Expansion terms:", ", ".join(expand_query(args.query)) or "none")
    results = engine.search(args.query, args.mode, args.top_k)
    for rank, result in enumerate(results, 1):
        job = result["job"]
        print(f"{rank}. {job['title']} | {job['company']} | {job['location']} | score={result['score']:.3f}")
        print("   Matched skills:", ", ".join(result["matched_skills"]) or "none")
    if not results:
        print("No matching postings.")


if __name__ == "__main__":
    main()
