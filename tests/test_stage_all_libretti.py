import json
import tempfile
import unittest
from pathlib import Path
from subprocess import CompletedProcess
from unittest.mock import patch

from stage_all_libretti import reuse_candidates, stage_batch


def candidate(directory, bwv, **overrides):
    digest = "0" * 64
    directory.mkdir(parents=True, exist_ok=True)
    source = {
        "id": bwv,
        "source": f"https://bachcantatatexts.org/BWV{bwv}.json",
        "sha256": digest,
        "stage": "source_candidate_only",
        "movements": [{"number": "1", "category": "poetry",
                       "originals": [{"language": "de", "text": "Historischer Text"}]}],
        **overrides,
    }
    row = {"id": bwv, "status": "candidate", "sha256": digest, "movements": 1}
    (directory / f"bwv-{bwv}.json").write_text(json.dumps(source), encoding="utf-8")
    (directory / "report.json").write_text(json.dumps({"results": [row]}), encoding="utf-8")
    return row


class StagingReuseTests(unittest.TestCase):
    def test_fresh_requests_exclude_reused_ids_and_keep_order(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            original = root / "previous" / "batch-01"
            row = candidate(original, 71)
            reused = reuse_candidates(root / "previous")
            output = root / "next" / "batch-01"

            def fake_worker(command, *, check):
                start, end = command.index("--ids") + 1, command.index("--limit")
                self.assertEqual(command[start:end], ["73"])
                candidate(Path(command[-1]), 73)
                return CompletedProcess(command, 0)

            with patch("stage_all_libretti.subprocess.run", side_effect=fake_worker):
                report, code = stage_batch([73, 71], output, reused)
            self.assertEqual(code, 0)
            self.assertEqual([item["id"] for item in report], [73, 71])
            self.assertEqual(report[1], row)
            self.assertTrue((output / "bwv-73.json").is_file())
            self.assertEqual((output / "bwv-71.json").read_bytes(),
                             (original / "bwv-71.json").read_bytes())
            result = json.loads((output / "report.json").read_text(encoding="utf-8"))
            self.assertEqual(result["candidates"], 2)
            self.assertEqual(result["candidates_reused"], 1)

    def test_refuses_divergent_or_alternate_source(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for overrides in ({"sha256": "1" * 64}, {"source": "https://example.org/"},
                              {"stage": "consulta_historica_sem_cotejo"},
                              {"movements": [{"category": "poetry", "originals": [
                                  {"language": "en", "text": "Modern translation"}]}]}):
                with self.subTest(overrides=overrides):
                    candidate(root / "batch-01", 71, **overrides)
                    with self.assertRaises(ValueError):
                        reuse_candidates(root)

    def test_ignores_stale_report_if_worker_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "batch-01"
            candidate(output, 71)
            with patch("stage_all_libretti.subprocess.run", return_value=CompletedProcess([], 1)):
                report, code = stage_batch([71], output, {})
            self.assertEqual(code, 1)
            self.assertEqual(report[0]["status"], "requires_manual_research")
            self.assertFalse((output / "bwv-71.json").exists())

if __name__ == "__main__":
    unittest.main()
