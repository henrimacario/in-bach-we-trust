"""Monta a ficha preliminar BWV 147 a partir de pesquisa e candidato histórico.

Uso: python complete_bwv147.py --candidate editorial-staging/bwv-147.json
A saída padrão é um arquivo de revisão, fora de data/studies.
Compare o original e as traduções antes de promover a ficha.
"""
import argparse
import hashlib
import json
from pathlib import Path
from audit_libretti import normalize
from editorial import validate_study, read_const, load_batches

ROOT = Path(__file__).resolve().parent
FIELDS = ("title", "form", "voices", "analysis", "listen", "pt", "en")
SOURCE_URL = "https://bachcantatatexts.org/BWV147.json"

def assemble(research, candidate):
    if research["id"] != 147 or research["status"] != "research_only":
        raise ValueError("Pesquisa BWV 147 esperada")
    if (candidate.get("id") != 147 or candidate.get("stage") != "source_candidate_only"
            or candidate.get("source") not in {SOURCE_URL, "https://sites.ualberta.ca/~wfb/cantatas/147.html"}):
        raise ValueError("Candidato com proveniência divergente")
    digest = candidate.get("sha256", "")
    if len(digest) != 64 or any(c not in "0123456789abcdef" for c in digest):
        raise ValueError("Hash de origem inválido")
    source_movements = candidate["movements"]
    research_movements = research["movements"]
    if len(source_movements) != 10 or len(research_movements) != 10:
        raise ValueError("Esperados dez movimentos da versão Leipzig")
    movements = []
    for i, (edited, original) in enumerate(zip(research_movements, source_movements), 1):
        if edited["number"] != i or str(original["number"]) != str(i):
            raise ValueError(f"Numeração divergente no movimento {i}")
        texts = original["originals"]
        if not texts or any(t["language"] != "de" for t in texts):
            raise ValueError(f"Original alemão ausente ou divergente: {i}")
        german = "\n".join(t["text"].strip() for t in texts)
        if not normalize(german).startswith(normalize(edited["title"])):
            raise ValueError(f"Incipit divergente: movimento {i}; conferir versão ou ortografia")
        if not all(edited.get(k) for k in FIELDS):
            raise ValueError(f"Pesquisa incompleta: movimento {i}")
        movements.append({**{k: edited[k] for k in FIELDS}, "de": german})
    sources = [{k: s[k] for k in ("title", "url")} for s in research["sources"][:2]]
    sources.append({"title": "Fonte histórica candidata; conferir variantes", "url": candidate["source"]})
    recording = research["recording"]
    study = {
        "subtitle": "Coração, boca, obras e vida",
        "facts": [
            ["Primeira execução da versão de Leipzig", "02/07/1723"],
            ["Movimentos", "10, em duas partes"],
            ["Libreto", research["librettist"]],
            ["Ocasião", research["occasion"]],
        ],
        "overview_title": "Testemunho, visitação e alegria",
        "overview": [research["overview"], "Os recitativos introduzem o louvor de Maria e a visita a Isabel; as árias desenvolvem a confissão de fé. Os dois corais unem as partes com uma mesma música."],
        "highlight": "Compare os corais dos movimentos 6 e 10 e a alternância entre árias de câmara e a formação festiva.",
        "sections": [
            ["História", research["version"]],
            ["Bíblia", "; ".join(research["bible"])],
            ["Forma", "Duas partes: movimentos 1–6 e 7–10."],
            ["Instrumentação", "Soli e coro SATB, trompete, dois oboés, oboé d'amore, dois oboés da caccia, cordas e contínuo."],
            ["Escuta", "Escute a figuração instrumental em tercinas nos dois corais, distinguindo-a da melodia coral."],
            ["Revisão", "Texto histórico importado como candidato; traduções próprias preliminares, variantes e análise a conferir. Reprodução incorporada não testada."],
        ],
        "movements": movements,
        "recordings": [{"performer": recording["performer"] + " — " + recording["conductor"],
                        "description": "Grote Kerk, Naarden; gravação de 13/12/2018, publicada em 24/12/2020. Referência externa; reprodução incorporada não testada.",
                        "url": recording["url"]}],
        "sources": sources,
    }
    patch = {"id": 147, "status": "draft", "sources": sources, "study": study}
    validate_study(patch)
    return [patch]

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--candidate", type=Path, required=True)
    parser.add_argument("--output", type=Path, default=ROOT / "editorial-staging" / "review-bwv147.json")
    args = parser.parse_args()
    output = args.output.resolve()
    if (ROOT / "data/studies").resolve() in output.parents:
        parser.error("Saída direta para o acervo proibida; revisão manual necessária")
    _, _, catalog = read_const((ROOT / "index.html").read_text(encoding="utf-8"), "W")
    catalog, _ = load_batches(catalog, ROOT / "data/studies")
    work = next((w for w in catalog if w["id"] == 147), None)
    if work is None or work.get("study"):
        parser.error("BWV 147 ausente ou já estudada")
    research = json.loads((ROOT / "data/research/bwv147.json").read_text(encoding="utf-8"))
    raw = args.candidate.read_bytes()
    patch = assemble(research, json.loads(raw))
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("x", encoding="utf-8") as stream:
        json.dump(patch, stream, ensure_ascii=False, indent=2)
        stream.write("\n")
    print(f"Ficha candidata: {output} | 10 movimentos | SHA256 candidato {hashlib.sha256(raw).hexdigest()}")
    print("Revisar texto e traduções antes de copiar para data/studies.")

if __name__ == "__main__":
    main()
