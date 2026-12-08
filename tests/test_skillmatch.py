import csv
import tempfile
import unittest
from pathlib import Path
from skillmatch.data import load_jobs, SAMPLE
from skillmatch.search import SearchEngine
from skillmatch.text import tokenize, extract_skills, expand_query
from evaluate import metrics, create_pool, read_queries, read_qrels
from prepare_data import prepare


class SkillMatchTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.engine = SearchEngine(load_jobs(SAMPLE))

    def test_tokenization(self):
        self.assertEqual(tokenize("A C++ and C# .NET developer"), ["c++", "c#", ".net", "developer"])
        self.assertNotIn("java", extract_skills("JavaScript"))
        self.assertIn("python", extract_skills("Python and SQL"))
        self.assertEqual(
            extract_skills("ML, machine learning, NLP, natural language processing, AWS, Amazon Web Services"),
            {"machine learning", "natural language processing", "aws"},
        )
        self.assertEqual(extract_skills("HTML XML NLPtools AWSome"), {"html"})

    def test_bm25(self):
        results = self.engine.search("C++ embedded systems firmware")
        self.assertEqual(results[0]["job"]["job_id"], "s07")
        self.assertEqual(self.engine.search(""), [])
        self.assertEqual(self.engine.search("zzzznotfound"), [])
        self.assertLessEqual(len(self.engine.search("Python", top_k=2)), 2)

    def test_enhancement(self):
        self.assertIn("learning", expand_query("ML"))
        self.assertGreater(len(self.engine.search("ML", "enhanced")), len(self.engine.search("ML")))
        self.assertIn("python", self.engine.search("Python ML", "enhanced")[0]["matched_skills"])
        self.assertIn("machine learning", self.engine.search("Python ML", "enhanced")[0]["matched_skills"])

    def test_frontend_does_not_assume_react(self):
        for query in ("frontend developer", "Frontend developer using Vue"):
            with self.subTest(query=query):
                self.assertNotIn("react", expand_query(query))

    def test_cloud_does_not_assume_provider(self):
        for query in ("cloud engineer", "Cloud engineer with Azure experience"):
            with self.subTest(query=query):
                self.assertTrue({"aws", "azure", "gcp"}.isdisjoint(expand_query(query)))

    def test_metrics(self):
        score = metrics(["a", "b"], {"a": 2, "b": 0}, 2)
        self.assertAlmostEqual(score["ndcg"], 1.0)
        self.assertAlmostEqual(score["precision"], 0.5)
        self.assertAlmostEqual(score["judged"], 1.0)
        self.assertEqual(metrics([], {}, 10)["ndcg"], 0.0)

    def test_data_preparation(self):
        with tempfile.TemporaryDirectory() as folder:
            raw, output = Path(folder)/"raw.csv", Path(folder)/"jobs.csv"
            with raw.open("w", newline="") as file:
                writer = csv.writer(file)
                writer.writerow(["job_id", "job_title", "job_description", "company_name"])
                writer.writerows([["1", "Developer", "Python  APIs", "Example"], ["1", "Duplicate", "Text", "Example"], ["2", "Missing", "", "Example"]])
            self.assertEqual(prepare(raw, output), 1)
            self.assertEqual(load_jobs(output)[0]["description"], "Python APIs")

    def test_pool_and_qrels(self):
        root = SAMPLE.parent
        queries = read_queries(root / "sample_queries.csv")
        qrels = read_qrels(root / "sample_qrels.csv", queries, self.engine)
        self.assertEqual(len(qrels), 6)
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "pool.csv"
            create_pool(self.engine, queries, path)
            with path.open(newline="") as file:
                rows = list(csv.DictReader(file))
            self.assertTrue(rows)
            self.assertTrue(all(row["relevance"] == "" for row in rows))
            with self.assertRaises(FileExistsError):
                create_pool(self.engine, queries, path)

    def test_baseline_scores_and_order(self):
        jobs = [
            {"job_id": "a", "title": "Python", "description": "Python"},
            {"job_id": "b", "title": "Python", "description": "SQL"},
            {"job_id": "c", "title": "Java", "description": "SQL"},
        ]
        engine = SearchEngine(jobs)

        results = engine.search("Python", mode="baseline")

        self.assertEqual(
            [result["job"]["job_id"] for result in results],
            ["a", "b"],
        )
        self.assertAlmostEqual(results[0]["score"], 0.6714337561)
        self.assertAlmostEqual(results[1]["score"], 0.4700036292)
        self.assertEqual(engine.k1, 1.5)
        self.assertEqual(engine.b, 0.75)
if __name__ == "__main__":
    unittest.main()
