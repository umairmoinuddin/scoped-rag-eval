import unittest
from retrieval import ask, evaluate, read


class Policy(unittest.TestCase):
    def test_matrix(self):
        self.assertEqual(evaluate(True)["errors"], [])
        self.assertGreater(evaluate(True)["correct"], evaluate(False)["correct"])

    def test_revocation(self):
        rows = read("knowledge") + [
            ["atlas", "finance", "travel", 3, "Rail ticket limit is 10."]
        ]
        self.assertIsNone(ask(rows, "atlas", "staff", "rail ticket"))

    def test_other_tenant_cannot_change_answer(self):
        rows = read("knowledge")

        def query(data):
            return ask(data, "atlas", "staff", "rail ticket")

        self.assertEqual(
            query(rows), query(rows + [["cedar", "staff", "other", 1, "Rail ticket."]])
        )

    def test_duplicate(self):
        rows = read("knowledge")
        self.assertIsNone(ask(rows + [rows[1]], "atlas", "staff", "rail ticket"))

    def test_source(self):
        self.assertIn(
            "120", ask(read("knowledge"), "atlas", "staff", "rail ticket")["quote"]
        )

    def test_unknown_role(self):
        self.assertIsNone(ask(read("knowledge"), "atlas", "admin", "rail ticket"))

    def test_no_numeric_confirmation(self):
        self.assertIsNone(
            ask(read("knowledge"), "atlas", "staff", "rail ticket limit 300?")
        )

    def test_tracked_results(self):
        self.assertEqual(
            read("results"), {"baseline": evaluate(False), "aliases": evaluate(True)}
        )

    def test_ranked_access_and_revisions(self):
        from ranking import rank, index

        data = read("knowledge")
        index.cache_clear()
        for tenant, price in [("atlas", "120"), ("cedar", "300"), ("atlas", "120")]:
            ranked, answer = rank(data, tenant, "staff", "train fare cap")
            self.assertIn(price, answer["quote"])
            self.assertEqual(ranked[0][0], "travel")
        self.assertEqual(index.cache_info().hits, 1)
        self.assertIsNone(
            rank(
                data + [["atlas", "finance", "travel", 3, "Train fare cap."]],
                "atlas",
                "staff",
                "train fare cap",
            )[1]
        )

    def test_typo_is_candidate_only(self):
        from ranking import rank

        ranked, answer = rank(read("knowledge"), "atlas", "staff", "raill ticket")
        self.assertIn(("travel", 2), ranked)
        self.assertIsNone(answer)
