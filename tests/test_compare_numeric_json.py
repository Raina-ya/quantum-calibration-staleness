import unittest

from scripts.compare_numeric_json import differences


class CompareNumericJsonTests(unittest.TestCase):
    def test_accepts_float_roundoff_and_ignores_generated_at(self):
        left = {"generated_at": "old", "estimate": 0.1459871849237291}
        right = {"generated_at": "new", "estimate": 0.14598718492372914}
        self.assertEqual([], differences(left, right, abs_tol=1e-15, rel_tol=1e-12))

    def test_rejects_material_numeric_difference(self):
        found = differences({"estimate": 0.14}, {"estimate": 0.15}, abs_tol=1e-15, rel_tol=1e-12)
        self.assertEqual(1, len(found))

    def test_rejects_structure_and_non_numeric_differences(self):
        self.assertTrue(differences({"a": 1}, {"b": 1}, abs_tol=1e-15, rel_tol=1e-12))
        self.assertTrue(differences({"status": "ok"}, {"status": "bad"}, abs_tol=1e-15, rel_tol=1e-12))


if __name__ == "__main__":
    unittest.main()
