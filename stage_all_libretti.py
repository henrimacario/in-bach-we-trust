"""Prepara e reaproveita candidatos de pesquisa em lotes sem alterar o site."""
import argparse
import json
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from tempfile import TemporaryDirectory
from editorial import read_const, load_batches
from stage_libretti import TERMS

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "editorial-staging-all"

def reuse_candidates(directory):
    """Confere os candidatos do artefato com o relatório de cada lote."""
    reused = {}
    for report_path in sorted(directory.glob("batch-*/report.json")):
        report = json.loads(report_path.read_text(encoding="utf-8"))
        for row in report["results"]:
            if row["status"] != "candidate":
                continue
            bwv = row["id"]
            if type(bwv) is not int or bwv in reused:
                raise ValueError(f"{report_path}: identificador de candidato inválido ou duplicado: {bwv}")
            raw = report_path.with_name(f"bwv-{bwv}.json").read_bytes()
            source = json.loads(raw)
            digest = row["sha256"]
            movements = source["movements"]
            if (
                source["id"] != bwv
                or source["source"] != f"https://bachcantatatexts.org/BWV{bwv}.json"
                or source["stage"] != "source_candidate_only"
                or not re.fullmatch("[0-9a-f]{64}", digest)
                or source["sha256"] != digest
                or not isinstance(movements, list)
                or not movements
                or len(movements) != row["movements"]
            ):
                raise ValueError(f"{report_path}: candidato divergente do relatório: BWV {bwv}")
            for movement in movements:
                originals = movement["originals"]
                if (
                    not isinstance(originals, list)
                    or not originals and movement["category"] != "instrumental"
                    or any(original["language"] not in {"de", "la", "el", "it"}
                           or not original["text"].strip() for original in originals)
                ):
                    raise ValueError(f"{report_path}: texto histórico inválido: BWV {bwv}")
            reused[bwv] = (row, raw)
    if not reused:
        raise ValueError(f"{directory}: nenhum candidato reutilizável")
    return reused


def stage_batch(ids, directory, reused):
    directory.mkdir(parents=True, exist_ok=True)
    results = {bwv: reused[bwv][0] for bwv in ids if bwv in reused}
    fresh = [bwv for bwv in ids if bwv not in results]
    returncode = 0
    if fresh:
        with TemporaryDirectory(dir=directory) as staging:
            staging = Path(staging)
            command = [sys.executable, str(ROOT / "stage_libretti.py"), "--ids",
                       *map(str, fresh), "--limit", "30", "--output", str(staging)]
            returncode = subprocess.run(command, check=False).returncode
            report = staging / "report.json"
            if report.exists():
                fetched = json.loads(report.read_text(encoding="utf-8"))["results"]
                if [row["id"] for row in fetched] != fresh:
                    raise ValueError(f"{directory}: relatório divergente")
            else:
                fetched = [{"id": bwv, "status": "requires_manual_research",
                            "reason": "lote sem relatório"} for bwv in fresh]
            for row in fetched:
                bwv = row["id"]
                file = directory / f"bwv-{bwv}.json"
                if row["status"] == "candidate":
                    (staging / file.name).replace(file)
                else:
                    file.unlink(missing_ok=True)
                results[bwv] = row
    for bwv in ids:
        if bwv in reused:
            (directory / f"bwv-{bwv}.json").write_bytes(reused[bwv][1])
    ordered = [results[bwv] for bwv in ids]
    report = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "source": TERMS,
        "attempted": len(ids),
        "candidates": sum(row["status"] == "candidate" for row in ordered),
        "candidates_reused": len(ids) - len(fresh),
        "results": ordered,
    }
    (directory / "report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    return ordered, returncode


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--reuse", type=Path, help="Diretório extraído de um artefato anterior de staging")
    parser.add_argument("--output", type=Path, default=OUT)
    args = parser.parse_args()
    _, _, original = read_const((ROOT / "index.html").read_text(encoding="utf-8"), "W")
    catalog, _ = load_batches(original, ROOT / "data/studies")
    pending = [w["id"] for w in catalog if not w.get("study")]
    reused = reuse_candidates(args.reuse) if args.reuse else {}
    args.output.mkdir(parents=True, exist_ok=True)
    results = []
    failures = []
    for offset in range(0, len(pending), 30):
        ids = pending[offset:offset+30]
        directory = args.output / f"batch-{offset//30+1:02d}"
        report, returncode = stage_batch(ids, directory, reused)
        results.extend(report)
        if returncode:
            failures.append({"offset": offset, "code": returncode})
    summary = {"catalogued": len(catalog), "studies_preliminary": len(catalog)-len(pending), "attempted": len(pending), "candidates": sum(r["status"]=="candidate" for r in results), "candidates_reused": sum(bwv in reused for bwv in pending), "manual_research": [r for r in results if r["status"]!="candidate"], "batch_failures": failures, "results": results}
    if len(results) != len(pending):
        raise ValueError("Cobertura divergente")
    (args.output / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({k:v for k,v in summary.items() if k!="results"}, ensure_ascii=False, indent=2))
    if pending and not summary["candidates"]:
        raise SystemExit("Nenhuma fonte obtida.")

if __name__ == "__main__":
    main()
