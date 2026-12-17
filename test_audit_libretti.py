import unittest
from audit_libretti import compare, normalize
class AuditTest(unittest.TestCase):
    def test_normalization(self):
        self.assertEqual(normalize("Ähre, groß!"), normalize("ÄHRE groß"))
    def test_matching(self):
        self.assertEqual(compare({"movements":[{"de":"A, B!"}]},{"movements":[{"originals":[{"text":"a b"}],"category":"aria"}]})["status"], "normalized_match")
    def test_difference(self):
        self.assertEqual(compare({"movements":[{"de":"A"}]},{"movements":[{"originals":[{"text":"B"}],"category":"aria"}]})["status"], "review_required")
    def test_count(self):
        self.assertEqual(compare({"movements":[]},{"movements":[{}]})["status"],"movement_count_mismatch")
    def test_instrumental(self):
        self.assertEqual(compare({"movements":[{"de":"instrumental"}]},{"movements":[{"originals":[],"category":"instrumental"}]})["checks"][0]["status"], "instrumental_check_required")
if __name__ == "__main__":
    unittest.main()
