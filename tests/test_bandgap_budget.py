import importlib.util
import json
from pathlib import Path
import unittest

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("bandgap_budget", ROOT / "scripts/02_bandgap_budget.py")
search = importlib.util.module_from_spec(spec)
spec.loader.exec_module(search)


class QueryPolicyTest(unittest.TestCase):
    def setUp(self):
        self.config = json.loads((ROOT / "config.yaml").read_text())
        self.order = np.arange(25)
        self.total = self.config["initial"] + self.config["additional"]

    def test_only_selected_labels_are_read(self):
        for method in ("bayesian", "random"):
            with self.subTest(method=method):
                calls = []

                class LabelSpy:
                    def __getitem__(self, index):
                        self_test.assertIsInstance(index, (int, np.integer))
                        self_test.assertNotIn(index, calls)
                        calls.append(index)
                        return float(index) / 10

                self_test = self
                oracle = search.Oracle(LabelSpy())
                if method == "bayesian":
                    _, trace = search.bayesian_search(np.eye(25), oracle.query, self.order, self.config)
                    self.assertEqual(calls[self.config["initial"]:], [row[0] for row in trace])
                else:
                    search.random_search(oracle.query, self.order, self.total)
                self.assertEqual(len(calls), self.total)
                self.assertEqual(calls[:self.config["initial"]], list(self.order[:self.config["initial"]]))
                self.assertEqual(list(oracle.history), calls)

    def test_repeated_query_is_rejected(self):
        oracle = search.Oracle([1.5])
        self.assertEqual(oracle.query(0), 1.5)
        with self.assertRaises(ValueError):
            oracle.query(0)


if __name__ == "__main__":
    unittest.main()
