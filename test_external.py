import json
from pathlib import Path
import unittest
from external import interval


class External(unittest.TestCase):
    def test_recorded(self):
        s = json.loads(Path("external.json").read_text())
        self.assertEqual(len(s["rows"]), 300)
        self.assertEqual(len({r["id"] for r in s["rows"]}), 300)
        self.assertEqual(s["paired_ci"], interval(s["rows"]))
        for k in ["overlap", "bm25"]:
            self.assertEqual(sum(r[k] for r in s["rows"]), s["hits"][k])
