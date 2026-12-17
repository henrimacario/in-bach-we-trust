import unittest
from copy import deepcopy
from complete_pending import assemble

def fixture(bwv=80, count=8):
    research = {
        "id": bwv, "status": "research_only", "date": "Fixture",
        "librettist": "Fixture", "occasion": "Fixture", "instrumentation": "Fixture",
        "sources": [{"title": "Fixture", "url": "https://example.org"}],
        "recording": {"url": "https://example.org/recording"},
        "movements": [
            {"number": i, "title": f"Test {i}", "form": "Coro", "voices": "SATB",
             "analysis": "Análise", "listen": "Escuta", "pt": "Português", "en": "English"}
            for i in range(1, count+1)
        ]
    }
    candidate = {"id": bwv, "stage": "source_candidate_only",
                 "source": f"https://bachcantatatexts.org/BWV{bwv}.json",
                 "sha256": "a"*64, "movements": [
                    {"number": str(i), "originals": [{"language":"de","text":f"Test {i}\nHistorischer Text"}]}
                    for i in range(1, count+1)
                 ]}
    return research, candidate

class PendingTests(unittest.TestCase):
    def test_two_works(self):
        for bwv, count in [(80,8),(211,10)]:
            research, candidate = fixture(bwv,count)
            before = deepcopy(research)
            patch = assemble(research, candidate)[0]
            self.assertEqual(patch["id"], bwv)
            self.assertEqual(patch["status"], "draft")
            self.assertEqual(len(patch["study"]["movements"]), count)
            self.assertEqual(patch["study"]["movements"][0]["pt"], "Português")
            self.assertEqual(research,before)
    def test_reject_invalid_candidate(self):
        for field,value in [("id",147),("stage","published"),("source","https://example.org"),("sha256","invalid")]:
            research,candidate=fixture()
            candidate[field]=value
            with self.assertRaises(ValueError):
                assemble(research,candidate)
    def test_reject_movement_mismatch(self):
        for field,value in [("number","99"),("originals",[]),("originals",[{"language":"en","text":"Test 1"}]),("originals",[{"language":"de","text":"Another work"}])]:
            research,candidate=fixture()
            candidate["movements"][0][field]=value
            with self.assertRaises(ValueError):
                assemble(research,candidate)
    def test_reject_missing_translation(self):
        research,candidate=fixture()
        research["movements"][0]["pt"]=""
        with self.assertRaises(ValueError):
            assemble(research,candidate)

if __name__=="__main__":
    unittest.main()
