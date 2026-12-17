import hashlib
import json
import tempfile
import unittest
import zipfile
from pathlib import Path
from package_candidate import package

class CandidateTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.dist = self.root / "dist"
        self.out = self.root / "candidate"
        self.dist.mkdir()
        (self.dist / "media").mkdir()
        (self.dist / "index.html").write_text("<html>fixture</html>", encoding="utf-8")
        (self.dist / "acervo-status.json").write_text(json.dumps({"catalogued":207,"movements":1413}), encoding="utf-8")
        self.names = ["bwv140-"+str(i)+".ogg" for i in range(1,8)] + ["bwv1.jpg","bwv29.jpg","bwv56.jpg","bwv140.jpg","bwv147-10.ogg"]
        self.rows = [{"arquivo":name,"verificado":True} for name in self.names]
        for name in self.names:
            (self.dist / "media" / name).write_bytes(b"fixture")
        self.write_report()
    def write_report(self):
        (self.dist / "midias-status.json").write_text(json.dumps(self.rows), encoding="utf-8")
    def test_package_and_hash(self):
        package(self.dist,self.out,"test-commit")
        report = json.loads((self.out / "manifest.json").read_text(encoding="utf-8"))
        archive = self.out / report["archive"]
        self.assertEqual(report["archive_sha256"],hashlib.sha256(archive.read_bytes()).hexdigest())
        with zipfile.ZipFile(archive) as z:
            self.assertIn("index.html",z.namelist())
            self.assertEqual(len([n for n in z.namelist() if n.startswith("media/")]),12)
            for item in report["files"]:
                self.assertEqual(hashlib.sha256(z.read(item["path"])).hexdigest(),item["sha256"])
    def test_unverified_media(self):
        self.rows[0]["verificado"] = False
        self.write_report()
        with self.assertRaises(ValueError):
            package(self.dist,self.out,"test")
    def test_missing_media(self):
        (self.dist / "media" / self.names[0]).unlink()
        with self.assertRaises(ValueError):
            package(self.dist,self.out,"test")
    def test_wrong_inventory(self):
        self.rows[0]["arquivo"] = "other.ogg"
        self.write_report()
        with self.assertRaises(ValueError):
            package(self.dist,self.out,"test")
if __name__ == "__main__":
    unittest.main()
