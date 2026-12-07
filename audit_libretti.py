"""Compara libretos editoriais com candidatos históricos obtidos pelo staging.
Não modifica fichas, não redistribui texto moderno e não certifica traduções.
Uso: python audit_libretti.py --candidates editorial-staging-all --output audit.json
"""
import argparse
import json
import re
import unicodedata
from difflib import SequenceMatcher
from pathlib import Path
from editorial import read_const, load_batches

ROOT = Path(__file__).resolve().parent

def normalize(value):
    value = unicodedata.normalize("NFKC", value).casefold()
    return re.sub(r"[^\w]+", " ", value, flags=re.UNICODE).strip()

def compare(study, candidate):
    edited = study["movements"]
    originals = candidate["movements"]
    if len(edited) != len(originals):
        return {"status": "movement_count_mismatch", "editorial": len(edited), "source": len(originals)}
    checks = []
    for i, (movement, original) in enumerate(zip(edited, originals), 1):
        texts = original["originals"]
        if not texts and original["category"] == "instrumental":
            checks.append({"movement": i, "status": "instrumental_check_required"})
            continue
        target = normalize(movement["de"])
        source = normalize(" ".join(t["text"] for t in texts))
        similarity = SequenceMatcher(None, target, source, autojunk=False).ratio()
        checks.append({"movement": i, "status": "normalized_match" if target and target == source else "review_required", "similarity": round(similarity, 4)})
    return {"status": "review_required" if any(c["status"] != "normalized_match" for c in checks) else "normalized_match", "checks": checks}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--candidates", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    _, _, catalog = read_const((ROOT / "index.html").read_text(encoding="utf-8"), "W")
    catalog, _ = load_batches(catalog, ROOT / "data/studies")
    paths = {}
    for path in args.candidates.rglob("bwv-*.json"):
        data = json.loads(path.read_text(encoding="utf-8"))
        bwv = data["id"]
        if bwv in paths:
            raise ValueError(f"Candidato duplicado: {bwv}")
        if data.get("stage") != "source_candidate_only" or data.get("source") != f"https://bachcantatatexts.org/BWV{bwv}.json":
            raise ValueError(f"Proveniência inesperada: {bwv}")
        paths[bwv] = data
    rows = []
    for work in catalog:
        if not work.get("study"):
            continue
        bwv = work["id"]
        candidate = paths.get(bwv)
        rows.append({"id": bwv, **(compare(work["study"], candidate) if candidate else {"status": "source_not_available"})})
    counts = {}
    for row in rows:
        counts[row["status"]] = counts.get(row["status"], 0) + 1
    result = {"scope": "Comparação indicativa do texto histórico; variantes editoriais podem divergir. Não certifica traduções, análise, direitos ou reprodução.", "counts": counts, "results": rows}
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    print(json.dumps(counts, ensure_ascii=False))
if __name__ == "__main__":
    main()
