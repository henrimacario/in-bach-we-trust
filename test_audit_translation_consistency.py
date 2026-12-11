import unittest
from audit_translation_consistency import audit

def work(id, pairs):
    return {"id":id, "study":{"movements":[{"de":de,"pt":pt,"form":"Choral"} for de,pt in pairs]}}

class ConsistencyTest(unittest.TestCase):
    def test_repeated_original_with_divergence(self):
        r = audit([work(1,[("Gott\nist gut.","Deus é bom.")]),work(2,[("Gott ist gut.","Deus é bondoso.")])])
        self.assertEqual(r["divergent_groups"],1)
        self.assertEqual(r["repeated"][0]["occurrences"][1]["id"],2)

    def test_normalized_translation(self):
        r = audit([work(1,[("Gott ist gut.","Deus é\nbom."),("Gott ist gut.","Deus é bom.")])])
        self.assertEqual(r["consistent_groups"],1)

    def test_variants_not_merged(self):
        r = audit([work(1,[("Gott ist gut.","A"),("Gott ist groß.","B")])])
        self.assertEqual(r["groups"],0)

    def test_placeholder_excluded(self):
        r = audit([work(1,[("Instrumental — kein gesungener Text.","A"),("Instrumental — kein gesungener Text.","B"),("Text und Musik nicht überliefert.","C")])])
        self.assertEqual(r["excluded"],3)
        self.assertEqual(r["groups"],0)

if __name__ == "__main__":
    unittest.main()
