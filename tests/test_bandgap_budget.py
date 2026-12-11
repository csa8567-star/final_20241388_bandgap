import importlib.util
import json
from pathlib import Path
import unittest
from unittest.mock import patch

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("bandgap_budget", ROOT / "scripts/02_bandgap_budget.py")
search = importlib.util.module_from_spec(spec)
spec.loader.exec_module(search)
extension_spec = importlib.util.spec_from_file_location(
    "bandgap_budget50", ROOT / "scripts/04_bandgap_budget50.py"
)
extension = importlib.util.module_from_spec(extension_spec)
with patch.dict("sys.modules", {"02_bandgap_budget": search}):
    extension_spec.loader.exec_module(extension)


class QueryPolicyTest(unittest.TestCase):
    def setUp(self):
        self.config = json.loads((ROOT / "config.yaml").read_text())
        self.order = np.arange(60)

    def test_only_selected_labels_are_read(self):
        for method, total in (("bayesian", 15), ("random", 15),
                              ("bayesian", 50), ("random", 50)):
            with self.subTest(method=method, total=total):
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
                    config = {**self.config, "additional": total - self.config["initial"]}
                    _, trace = search.bayesian_search(np.eye(len(self.order)), oracle.query, self.order, config)
                    self.assertEqual(calls[self.config["initial"]:], [row[0] for row in trace])
                else:
                    search.random_search(oracle.query, self.order, total)
                    self.assertEqual(calls, list(self.order[:total]))
                self.assertEqual(len(calls), total)
                self.assertEqual(calls[:self.config["initial"]], list(self.order[:self.config["initial"]]))
                self.assertEqual(list(oracle.history), calls)

    def test_repeated_query_is_rejected(self):
        oracle = search.Oracle([1.5])
        self.assertEqual(oracle.query(0), 1.5)
        with self.assertRaises(ValueError):
            oracle.query(0)

    def test_features_and_candidate_order_do_not_depend_on_labels(self):
        data = pd.DataFrame({"composition": ["Si", "PbO", "TiO2", "CdS", "ZnO"],
                             "gap expt": [1.0, 2.0, 3.0, 4.0, 5.0]})
        excluded = self.config["excluded_elements"]
        features, labels = extension.prepare_oracle_data(data, excluded)
        changed = data.assign(**{"gap expt": [np.nan, 30, -10, np.inf, 2]})
        changed_features, changed_labels = extension.prepare_oracle_data(changed, excluded)
        np.testing.assert_array_equal(features, changed_features)
        np.testing.assert_array_equal(labels, [1, 3, 5])
        np.testing.assert_array_equal(changed_labels, [np.nan, -10, 2])

    def test_checkpoint_rejects_a_single_missing_discovery(self):
        random, bayesian = np.zeros((200, 11), dtype=int), np.zeros((200, 11), dtype=int)
        random[:77, 10] = 1
        random[0, 10] += 19
        bayesian[:130, 10] = 2
        bayesian[:127, 10] += 1
        extension.verify_checkpoint(random, bayesian, initial=5)
        bayesian[0, 10] -= 1
        with self.assertRaisesRegex(SystemExit, "15-query checkpoint mismatch"):
            extension.verify_checkpoint(random, bayesian, initial=5)


if __name__ == "__main__":
    unittest.main()
