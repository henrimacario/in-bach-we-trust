import json
import tempfile
import unittest
from pathlib import Path
from editorial import compile_catalog, load_batches, read_const
from stage_libretti import extract_candidate

def fixture():
    return {"id": 2, "status": "draft", "study": {
        "subtitle": "Exemplo", "facts": [["Data","Exemplo"]], "overview_title": "Exemplo",
        "overview": ["Exemplo"], "highlight": "Exemplo", "sections": [["1","Exemplo"]],
        "movements": [{k: "Exemplo" for k in ("title","form","voices","analysis","listen","de","pt","en")}],
        "sources": [{"title":"Exemplo","url":"https://example.org/"}],
        "recordings": [{"performer":"Exemplo","description":"Referência","url":"https://example.org/"}]}}
class PipelineTests(unittest.TestCase):
    def test_repository(self):
        root = Path(__file__).resolve().parents[1]
        html = (root / "index.html").read_text(encoding="utf-8")
        _, _, original = read_const(html, "W")
        compiled, report = compile_catalog(html, root / "data/studies")
        _, _, actual = read_const(compiled, "W")
        self.assertEqual(len(actual), len(original))
        self.assertEqual([w["id"] for w in actual], [w["id"] for w in original])
        self.assertGreaterEqual(report["studies_preliminary"], 27)
        self.assertIn(72, report["batch_ids"])
        self.assertEqual(len(next(w for w in actual if w["id"] == 72)["study"]["movements"]), 6)
        self.assertEqual(report["studies_preliminary"] + len(report["pending"]), report["catalogued"])
        for w in original:
            if w.get("study"):
                self.assertEqual(w, next(x for x in actual if x["id"] == w["id"]))
    def test_reject_duplicate_and_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "batch.json"
            p.write_text(json.dumps([fixture(),fixture()]))
            with self.assertRaises(ValueError):
                load_batches([{"id":2}], tmp)
            p.write_text(json.dumps([fixture()]))
            with self.assertRaises(ValueError):
                load_batches([{"id":2,"study":{"existing":True}}], tmp)
    def test_reject_incomplete(self):
        with tempfile.TemporaryDirectory() as tmp:
            patch = fixture()
            patch["study"]["movements"][0]["pt"] = ""
            (Path(tmp)/"batch.json").write_text(json.dumps([patch]))
            with self.assertRaises(ValueError):
                load_batches([{"id":2}],tmp)
    def test_staging_excludes_modern_translation(self):
        source = {"bwv_num":"2", "work_name":"Fixture", "movements":[
            {"mvt_num":"1","mvt_text_type":"instrumental","mvt_texts":[]},
            {"mvt_num":"2","mvt_text_type":"poetry","mvt_texts":[
                {"text_language":"de","text_plain":"Historischer Text"},
                {"text_language":"en","text_plain":"Do not retain"}]}],
            "notes":[{"note_text_plain":"Do not retain"}]}
        result = extract_candidate(source, 2, "https://bachcantatatexts.org/BWV2.json", "fixture")
        self.assertEqual(result["stage"],"source_candidate_only")
        self.assertEqual(len(result["movements"]),2)
        self.assertEqual(result["movements"][1]["originals"], [{"language":"de","text":"Historischer Text"}])
        self.assertNotIn("Do not retain",json.dumps(result))
        with self.assertRaises(ValueError):
            extract_candidate(source, 3, "https://example.org", "fixture")
if __name__ == "__main__":
    unittest.main()
