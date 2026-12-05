import unittest
from src.benchmark import make_dataset, evaluate

class BenchmarkTests(unittest.TestCase):
    def test_expected_number_of_duplicates(self):
        rows, truth = make_dataset(100, 0.5)
        self.assertEqual(len(rows), 100)
        self.assertEqual(len(truth), 20)
        self.assertEqual(len({r["RecordID"] for r in rows}), 100)
    def test_exact_detects_plain_duplicates(self):
        rows, truth = make_dataset(100, 0)
        r = evaluate(rows, truth, "exact", 1)
        self.assertEqual((r["true_positives"], r["false_negatives"]), (20, 0))
    def test_exact_misses_modified_duplicates(self):
        rows, truth = make_dataset(100, 1)
        r = evaluate(rows, truth, "exact", 1)
        self.assertEqual((r["true_positives"], r["false_negatives"]), (0, 20))
    def test_normalized_detects_modified_duplicates(self):
        rows, truth = make_dataset(100, 1)
        r = evaluate(rows, truth, "normalized", 1)
        self.assertEqual((r["true_positives"], r["false_positives"], r["false_negatives"]), (20, 0, 0))

if __name__ == "__main__":
    unittest.main()
