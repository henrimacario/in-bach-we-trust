"""Prepara todo o catálogo restante em lotes sequenciais e consolida o relatório.
Somente artefatos de pesquisa; nunca grava dados diretamente no site.
"""
import json
import subprocess
import sys
from pathlib import Path
from editorial import read_const, load_batches

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "editorial-staging-all"

def main():
    _, _, original = read_const((ROOT / "index.html").read_text(encoding="utf-8"), "W")
    catalog, _ = load_batches(original, ROOT / "data/studies")
    pending = [w["id"] for w in catalog if not w.get("study")]
    OUT.mkdir(parents=True, exist_ok=True)
    results = []
    failures = []
    for offset in range(0, len(pending), 30):
        ids = pending[offset:offset+30]
        directory = OUT / f"batch-{offset//30+1:02d}"
        process = subprocess.run([sys.executable, str(ROOT / "stage_libretti.py"), "--ids", *map(str, ids), "--limit", "30", "--output", str(directory)], check=False)
        report_path = directory / "report.json"
        if report_path.exists():
            report = json.loads(report_path.read_text(encoding="utf-8"))
            if [r["id"] for r in report["results"]] != ids:
                raise ValueError(f"Relatório divergente: lote {offset}")
            results.extend(report["results"])
        else:
            results.extend({"id": i, "status": "requires_manual_research", "reason": "lote sem relatório"} for i in ids)
        if process.returncode:
            failures.append({"offset": offset, "code": process.returncode})
    summary = {"catalogued": len(catalog), "studies_preliminary": len(catalog)-len(pending), "attempted": len(pending), "candidates": sum(r["status"]=="candidate" for r in results), "manual_research": [r for r in results if r["status"]!="candidate"], "batch_failures": failures, "results": results}
    if len(results) != len(pending):
        raise ValueError("Cobertura divergente")
    (OUT / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({k:v for k,v in summary.items() if k!="results"}, ensure_ascii=False, indent=2))
    if pending and not summary["candidates"]:
        raise SystemExit("Nenhuma fonte obtida.")

if __name__ == "__main__":
    main()
