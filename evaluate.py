"""Pool results for manual judgments or compare retrieval methods on qrels."""
import argparse
import csv
from math import log2
from pathlib import Path
from skillmatch.data import load_jobs, SAMPLE
from skillmatch.search import SearchEngine


def read_queries(path):
    with open(path, encoding="utf-8-sig", newline="") as file:
        queries = {}
        for row in csv.DictReader(file):
            qid, query = row["query_id"].strip(), row["query"].strip()
            if not qid or not query or qid in queries:
                raise ValueError("Query IDs must be unique and queries nonempty.")
            queries[qid] = query
    if not queries:
        raise ValueError("No queries found.")
    return queries


def read_qrels(path, queries, engine):
    qrels = {qid: {} for qid in queries}
    with open(path, encoding="utf-8-sig", newline="") as file:
        for row in csv.DictReader(file):
            qid, job_id = row["query_id"].strip(), row["job_id"].strip()
            if qid not in qrels or job_id not in engine.jobs or job_id in qrels[qid]:
                raise ValueError(f"Unknown or duplicate judgment: {qid}, {job_id}")
            grade = int(row["relevance"])
            if grade not in (0, 1, 2):
                raise ValueError("Grades must be 0, 1, or 2.")
            qrels[qid][job_id] = grade
    if any(not judgments for judgments in qrels.values()):
        raise ValueError("Each query needs judgments before evaluation.")
    return qrels


def dcg(grades):
    return sum((2 ** grade - 1) / log2(rank + 2) for rank, grade in enumerate(grades))


def metrics(ranked_ids, judgments, k=10):
    ranked_ids = ranked_ids[:k]
    grades = [judgments.get(job_id, 0) for job_id in ranked_ids]
    ideal = dcg(sorted(judgments.values(), reverse=True)[:k])
    return {"ndcg": dcg(grades) / ideal if ideal else 0.0,
            "precision": sum(grade > 0 for grade in grades) / k,
            "judged": sum(job_id in judgments for job_id in ranked_ids) / len(ranked_ids) if ranked_ids else 0.0}


def create_pool(engine, queries, path, k=15):
    # Union results from both methods; sort by ID to hide rank and method.
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        raise FileExistsError(f"Refusing to overwrite {path}; use a new output path.")
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=["query_id", "query", "job_id", "title", "description", "skills", "qualifications", "relevance"])
        writer.writeheader()
        for qid, query in queries.items():
            ids = {result["job"]["job_id"] for mode in ("baseline", "enhanced")
                   for result in engine.search(query, mode, k)}
            for job_id in sorted(ids):
                job = engine.jobs[job_id]
                writer.writerow({"query_id": qid, "query": query, "job_id": job_id,
                                 **{key: job[key] for key in ("title", "description", "skills", "qualifications")},
                                 "relevance": ""})
    print(f"Pool written to {path}. Manually label relevance before evaluating.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", default=str(SAMPLE))
    parser.add_argument("--queries", default="data/sample_queries.csv")
    parser.add_argument("--qrels", default="data/sample_qrels.csv")
    parser.add_argument("--pool", help="Write candidates for manual labeling instead of evaluating")
    args = parser.parse_args()
    engine = SearchEngine(load_jobs(args.data))
    queries = read_queries(args.queries)
    if args.pool:
        create_pool(engine, queries, args.pool)
        return
    qrels = read_qrels(args.qrels, queries, engine)
    if Path(args.data).resolve() == SAMPLE.resolve():
        print("Synthetic smoke-test data; these are not final experimental results.")
    print(f"Dataset: {args.data} | {len(queries)} queries")
    for mode in ("baseline", "enhanced"):
        scores = []
        print(f"\n{mode.upper()}")
        for qid, query in queries.items():
            ids = [result["job"]["job_id"] for result in engine.search(query, mode, 10)]
            score = metrics(ids, qrels[qid])
            scores.append(score)
            print(f"{qid}: nDCG@10={score['ndcg']:.3f} P@10={score['precision']:.3f} judged={score['judged']:.1%}")
        averages = {key: sum(score[key] for score in scores) / len(scores) for key in scores[0]}
        print(f"MEAN: nDCG@10={averages['ndcg']:.3f} P@10={averages['precision']:.3f} judged={averages['judged']:.1%}")


if __name__ == "__main__":
    main()
