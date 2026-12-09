"""In-memory BM25 inverted index and a small enhanced ranking method."""
from collections import Counter, defaultdict
from math import log
from .text import tokenize, expand_query, extract_skills, seniority

# Enhanced mode multiplies the score of a posting whose title level contradicts the query's.
SENIORITY_PENALTY = 0.7


def document_text(job):
    return " ".join(job.get(field, "") for field in ("title", "description", "skills", "qualifications", "location"))


class SearchEngine:
    def __init__(self, jobs, k1=1.5, b=0.75):
        self.jobs = {job["job_id"]: job for job in jobs}
        if not self.jobs or len(self.jobs) != len(jobs):
            raise ValueError("Jobs must be nonempty with unique IDs.")
        self.k1, self.b = k1, b
        self.postings = defaultdict(dict)
        self.lengths = {}
        self.skills = {}
        for job_id, job in self.jobs.items():
            text = document_text(job)
            tokens = tokenize(text)
            self.lengths[job_id] = len(tokens)
            self.skills[job_id] = extract_skills(text)
            for term, count in Counter(tokens).items():
                self.postings[term][job_id] = count
        self.average_length = max(1, sum(self.lengths.values()) / len(self.jobs))

    def bm25(self, terms):
        scores = defaultdict(float)
        for term in sorted(set(terms)):
            postings = self.postings.get(term, {})
            df = len(postings)
            if not df:
                continue
            idf = log(1 + (len(self.jobs) - df + 0.5) / (df + 0.5))
            for job_id, tf in postings.items():
                norm = self.k1 * (1 - self.b + self.b * self.lengths[job_id] / self.average_length)
                scores[job_id] += idf * tf * (self.k1 + 1) / (tf + norm)
        return scores

    def search(self, query, mode="baseline", top_k=10):
        if mode not in {"baseline", "enhanced"}:
            raise ValueError("Mode must be baseline or enhanced.")
        if top_k < 1 or not tokenize(query):
            return []
        scores = self.bm25(tokenize(query))
        extras = expand_query(query) if mode == "enhanced" else []
        query_skills = extract_skills(query)
        if mode == "enhanced":
            # Extra terms have less weight than the user's original words.
            for job_id, score in self.bm25(extras).items():
                scores[job_id] += 0.35 * score
            for job_id in scores:
                scores[job_id] += 0.5 * len(query_skills & self.skills[job_id])
            # If the query states a level (e.g., "junior"), demote titles at the opposite level.
            query_level = seniority(query)
            if query_level:
                for job_id in scores:
                    title_level = seniority(self.jobs[job_id]["title"])
                    if title_level and title_level != query_level:
                        scores[job_id] *= SENIORITY_PENALTY
        ranked = sorted(scores, key=lambda job_id: (-scores[job_id], job_id))[:top_k]
        return [{"job": self.jobs[job_id], "score": scores[job_id],
                 "matched_skills": sorted(query_skills & self.skills[job_id])}
                for job_id in ranked]
