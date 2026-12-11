"""Reporta divergências em traduções de movimentos com original integral idêntico.
Não compara melodias, não resolve variantes textuais e não modifica o acervo.
"""
import argparse
import hashlib
import json
import re
import unicodedata
from collections import defaultdict
from pathlib import Path
from editorial import read_const, load_batches

ROOT = Path(__file__).resolve().parent

def normalize(value):
    return re.sub(r"\s+", " ", unicodedata.normalize("NFC", value)).strip()

def audit(catalog):
    groups = defaultdict(list)
    excluded = 0
    examined = 0
    for work in catalog:
        for number, movement in enumerate(work.get("study", {}).get("movements", []), 1):
            original = normalize(movement["de"])
            if not original or original.casefold().startswith(("instrumental", "text und musik nicht überliefert")):
                excluded += 1
                continue
            examined += 1
            groups[original].append({
                "id": work["id"], "movement": number,
                "form": movement["form"], "pt": movement["pt"]
            })
    repeated = []
    for original, rows in sorted(groups.items()):
        if len(rows) < 2:
            continue
        divergent = len({normalize(r["pt"]) for r in rows}) > 1
        repeated.append({
            "original_sha256": hashlib.sha256(original.encode("utf-8")).hexdigest(),
            "incipit": original[:100],
            "status": "review_required" if divergent else "consistent",
            "occurrences": sorted(rows, key=lambda r: (r["id"], r["movement"]))
        })
    return {
        "scope": "Identidade textual integral após normalização NFC e espaços. Divergência não implica erro de tradução; variantes, fragmentos e melodias não comparados. Nenhuma alteração automática.",
        "examined": examined,
        "excluded": excluded,
        "groups": len(repeated),
        "divergent_groups": sum(g["status"] == "review_required" for g in repeated),
        "consistent_groups": sum(g["status"] == "consistent" for g in repeated),
        "repeated": repeated
    }

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    _, _, catalog = read_const((ROOT / "index.html").read_text(encoding="utf-8"), "W")
    catalog, _ = load_batches(catalog, ROOT / "data/studies")
    result = audit(catalog)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k:v for k,v in result.items() if k != "repeated"}, ensure_ascii=False))
    for group in result["repeated"]:
        if group["status"] == "review_required":
            print("TRANSLATION_REVIEW " + json.dumps({"incipit": group["incipit"], "occurrences": [{"id": r["id"], "movement": r["movement"]} for r in group["occurrences"]]}, ensure_ascii=False))

if __name__ == "__main__":
    main()
