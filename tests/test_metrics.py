import unittest
from fastapi.testclient import TestClient
from app import app
from metrics import Case,metrics,evaluate

class EvalTests(unittest.TestCase):
    def test_perfect(self):
        self.assertEqual(metrics(("a","b"),("a","b"),2),{"precision":1,"recall":1,"mrr":1})
    def test_fixed_k_short_ranking(self):
        self.assertEqual(metrics(("a",),("a",),4)["precision"],.25)
    def test_rank_cutoff(self):
        self.assertEqual(metrics(("a",),("b","a"),1)["mrr"],0)
    def test_reciprocal_rank(self):
        self.assertEqual(metrics(("a",),("b","a","c"),3)["mrr"],.5)
    def test_duplicate_rejected(self):
        with self.assertRaises(ValueError):metrics(("a",),("a","a"),2)
    def test_malformed_ids_rejected_with_value_error(self):
        for invalid in ((["nested"],), ({"nested": True},), "not-a-ranking", None):
            with self.subTest(invalid=invalid):
                with self.assertRaises(ValueError):
                    metrics(("a",), invalid, 2)

    def test_invalid_relevant_ids_in_evaluation(self):
        with self.assertRaises(ValueError):
            evaluate([Case("q", (["nested"],), (), ())], 1)

    def test_empty_truth_rejected(self):
        with self.assertRaises(ValueError):metrics((),("a",),1)
    def test_macro_delta(self):
        cases=[Case("A",("a",),("x","a"),("a",)),Case("B",("b",),("b",),("b",))]
        report=evaluate(cases,2)
        self.assertEqual(report["delta"]["mrr"],.25);self.assertEqual(report["citation_metrics"]["evaluated_queries"],0)
    def test_citation_checks(self):
        report=evaluate([Case("A",("a","b"),("x",),("a","x"),("a","b","z"))],2)
        self.assertAlmostEqual(report["citation_metrics"]["precision"],2/3)
        self.assertAlmostEqual(report["citation_metrics"]["in_top_k"],1/3)
    def test_duplicate_queries_rejected(self):
        c=Case("q",("a",),(),())
        with self.assertRaises(ValueError):evaluate([c,c],1)
    def test_api(self):
        client=TestClient(app)
        body={"k":2,"cases":[{"query_id":"q","relevant":["r"],"baseline":["x"],"candidate":["r"]}]}
        response=client.post("/api/evaluate",json=body)
        self.assertEqual(response.status_code,200);self.assertEqual(response.json()["delta"]["recall"],1)
        self.assertEqual(client.post("/api/evaluate",json={**body,"k":0}).status_code,422)
        self.assertEqual(client.get("/").status_code,200)
