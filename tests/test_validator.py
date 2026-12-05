import unittest
from src.validator import find_duplicates, validate

class ValidatorTests(unittest.TestCase):
    def setUp(self):
        self.rows = [
            {"Student": "101", "Course": "CSCE411", "ID": "1"},
            {"Student": "102", "Course": "CSCE411", "ID": "2"},
            {"Student": "101", "Course": "CSCE411", "ID": "3"},
            {"Student": "101", "Course": " csce411 ", "ID": "4"},]
    def test_exact_matching(self):
        self.assertEqual(find_duplicates(self.rows, ["Student", "Course"]), [(2, 4)])
    def test_normalized_matching(self):
        self.assertEqual(
            find_duplicates(self.rows, ["Student", "Course"], normalize=True),
            [(2, 4), (2, 5)],)
    def test_unique_constraint_passes(self):
        self.assertEqual(find_duplicates(self.rows, ["ID"]), [])
    def test_single_column_constraint(self):
        self.assertEqual(find_duplicates(self.rows, ["Student"]), [(2, 4), (2, 5)])
    def test_model_validation(self):
        model = {"constraints": [{"name": "unique IDs", "columns": ["ID"]}]}
        results, duration = validate(model, self.rows, "exact")
        self.assertTrue(results[0]["valid"])
        self.assertGreaterEqual(duration, 0)

if __name__ == "__main__":
    unittest.main()
