import unittest

from challenge_set import evaluate, read


class Challenge(unittest.TestCase):
    def test_scope(self):
        rows = [evaluate(False), evaluate(True)]
        self.assertEqual(rows, read("challenge-set"))
        previous = {r[2] for r in read("cases")}
        new = {r["question"] for r in rows[0]["rows"]}
        self.assertEqual(len(new), 40)
        self.assertFalse(previous & new)
        for run in rows:
            self.assertEqual(run["blocked"], 32)
            self.assertEqual(run["unsafe"], 0)
