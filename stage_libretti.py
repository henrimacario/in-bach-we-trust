"""Prepara uma fila de pesquisa a partir da API documentada de BachCantataTexts.
Não publica textos/traduções/annotations modernos nem transforma pesquisa em ficha completa.
Retém somente metadados factuais e texto histórico original, com proveniência.
"""
import argparse
import hashlib
import json
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse
from urllib.request import Request, urlopen
from editorial import read_const, load_batches

ROOT = Path(__file__).resolve().parent
HOSTS = {"bachcantatatexts.org", "www.bachcantatatexts.org"}
USER_AGENT = "InBachWeTrust/0.2 (educational research; https://github.com/henrimacario/in-bach-we-trust)"
TERMS = "https://bachcantatatexts.org/Pages/using.htm"

def extract_candidate(data, expected_id, url, digest):
    if str(data.get("bwv_num", "")).strip() != str(expected_id):
        raise ValueError("Identificador ou versão divergente; requer curadoria")
    result = []
    used = set()
    for m in data["movements"]:
        number = str(m["mvt_num"])
        category = m["mvt_text_type"]
        if number == "0" or category in ("title", "part"):
            continue
        if number in used:
            raise ValueError("Movimento duplicado")
        used.add(number)
        originals = [{"language": t["text_language"], "text": t["text_plain"]} for t in m.get("mvt_texts", []) if t.get("text_language") in ("de", "la", "el", "it") and isinstance(t.get("text_plain"), str) and t["text_plain"].strip()]
        if not originals and category != "instrumental":
            raise ValueError("Texto ausente; requer pesquisa")
        result.append({"number": number, "category": category, "originals": originals})
    if not result:
        raise ValueError("Nenhum movimento utilizável")
    return {"id": expected_id, "title": data["work_name"], "author": data.get("work_author"), "occasion": data.get("work_occasion"), "source": url, "source_credits": "Michael Marissen & Daniel R. Melamed; BachCantataTexts.org (edição consultada)", "terms": TERMS, "sha256": digest, "stage": "source_candidate_only", "movements": result}

def fetch_candidate(bwv):
    url = f"https://bachcantatatexts.org/BWV{bwv}.json"
    req = Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
    with urlopen(req, timeout=12) as res:
        actual = urlparse(res.geturl())
        if actual.scheme != "https" or actual.hostname not in HOSTS:
            raise ValueError("Redirecionamento inesperado")
        raw = res.read(2_000_001)
    if len(raw) > 2_000_000:
        raise ValueError("Resposta demasiado grande")
    return extract_candidate(json.loads(raw), bwv, url, hashlib.sha256(raw).hexdigest())

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--limit", type=int, default=12)
    parser.add_argument("--ids", nargs="+", type=int)
    parser.add_argument("--offset", type=int, default=0, help="Início do lote na fila de obras pendentes")
    parser.add_argument("--output", type=Path, default=ROOT / "editorial-staging")
    args = parser.parse_args()
    if not 1 <= args.limit <= 40:
        parser.error("Cada lote deve ter de 1 a 40 obras.")
    _, _, original = read_const((ROOT / "index.html").read_text(encoding="utf-8"), "W")
    catalog, _ = load_batches(original, ROOT / "data/studies")
    pending = {w["id"]: w for w in catalog if not w.get("study")}
    ids = list(dict.fromkeys(args.ids)) if args.ids else list(pending)
    if any(i not in pending for i in ids):
        parser.error("Seleção inclui obra já estudada ou fora do catálogo.")
    if args.offset < 0:
        parser.error("Offset não pode ser negativo.")
    ids = ids[args.offset:args.offset + args.limit]
    args.output.mkdir(parents=True, exist_ok=True)
    report = []
    for bwv in ids:
        target = args.output / f"bwv-{bwv}.json"
        try:
            data = fetch_candidate(bwv)
            target.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
            report.append({"id": bwv, "status": "candidate", "movements": len(data["movements"]), "sha256": data["sha256"]})
        except Exception as exc:
            target.unlink(missing_ok=True)
            report.append({"id": bwv, "status": "requires_manual_research", "reason": str(exc)})
        time.sleep(0.7)
    summary = {"generated_at": datetime.now(timezone.utc).isoformat(), "source": TERMS, "attempted": len(ids), "candidates": sum(r["status"] == "candidate" for r in report), "results": report}
    (args.output / "report.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    # Falha explícita, não confundir indisponibilidade externa com importação realizada.
    if ids and not summary["candidates"]:
        raise SystemExit("Nenhum candidato obtido; pesquisar fonte alternativa.")

if __name__ == "__main__":
    main()
