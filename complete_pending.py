"""Prepara fichas de revisão das BWV 80, 147 e 211 sem alterar o acervo.

Execute primeiro stage_libretti.py --ids 80 147 211 --limit 3.
Depois: python complete_pending.py --candidates editorial-staging
Nenhuma tradução ou anotação moderna da API é importada.
"""
import argparse
import json
from pathlib import Path
from audit_libretti import normalize
from editorial import validate_study, read_const, load_batches
from complete_bwv147 import assemble as assemble147

ROOT = Path(__file__).resolve().parent
META = {
    80: ("Castelo forte é nosso Deus", "Confissão de fé e perseverança",
         "Acompanhe a melodia de Lutero no primeiro, segundo, quinto e oitavo movimentos.",
         8),
    211: ("Silêncio, não converseis — Cantata do Café", "Uma comédia musical sobre hábitos e casamento",
          "Compare a ária do café, a negociação com o pai e o trio final.", 10),
}
FIELDS = ("title", "form", "voices", "analysis", "listen", "pt", "en")

def assemble(research, candidate):
    bwv = research["id"]
    if bwv == 147:
        return assemble147(research, candidate)
    subtitle, heading, highlight, count = META[bwv]
    source = candidate.get("source")
    allowed = {f"https://bachcantatatexts.org/BWV{bwv}.json", f"https://sites.ualberta.ca/~wfb/cantatas/{bwv}.html"}
    if research.get("status") != "research_only":
        raise ValueError("Pesquisa preliminar esperada")
    if candidate.get("id") != bwv or candidate.get("stage") != "source_candidate_only" or source not in allowed:
        raise ValueError("Proveniência ou versão divergente")
    digest = candidate.get("sha256", "")
    if len(digest) != 64 or any(c not in "0123456789abcdef" for c in digest):
        raise ValueError("SHA256 de origem inválido")
    originals, edited = candidate["movements"], research["movements"]
    if len(originals) != count or len(edited) != count:
        raise ValueError(f"Esperados {count} movimentos")
    movements = []
    for i, (original, movement) in enumerate(zip(originals, edited), 1):
        if str(original.get("number")) != str(i) or movement.get("number") != i:
            raise ValueError(f"Numeração divergente: {i}")
        texts = original.get("originals", [])
        if not texts or any(t.get("language") != "de" or not str(t.get("text", "")).strip() for t in texts):
            raise ValueError(f"Original alemão ausente: {i}")
        german = "\n".join(t["text"].strip() for t in texts)
        # Rótulos de personagens e ortografia de época podem divergir.
        # Uma divergência interrompe o processo; nunca altera o original.
        incipit = german
        # Bischof inclui rótulos de personagens no libreto da cantata do café.
        # Ignorar apenas o primeiro rótulo conhecido para comparar, preservando-o no texto.
        if bwv == 211 and i in (3, 7) and source.endswith("/211.html"):
            lines = german.splitlines()
            if lines and lines[0].strip().casefold() in {"bass", "sopran", "tenor"}:
                incipit = "\n".join(lines[1:])
        if not normalize(incipit).startswith(normalize(movement["title"])):
            raise ValueError(f"Incipit divergente: {i}; conferir manualmente")
        if not all(isinstance(movement.get(k), str) and movement[k].strip() for k in FIELDS):
            raise ValueError(f"Pesquisa incompleta: {i}")
        movements.append({**{k: movement[k] for k in FIELDS}, "de": german})
    sources = [{"title": s["title"], "url": s["url"]} for s in research["sources"]]
    sources.append({"title": "Fonte histórica candidata — variantes a conferir", "url": source})
    overview = ("A cantata da Reforma incorpora quatro estrofes do hino de Martinho Lutero. "
                "As partes de trompete e tímpanos de Wilhelm Friedemann Bach pertencem a uma intervenção posterior."
                if bwv == 80 else
                "A comédia para três vozes alterna o narrador, o pai e a filha. "
                "O conflito sobre o consumo de café termina com uma negociação matrimonial.")
    study = {
        "subtitle": subtitle,
        "facts": [["Datação", research["date"]], ["Movimentos", str(count)],
                  ["Libreto", research["librettist"]], ["Ocasião", research["occasion"]]],
        "overview_title": heading, "overview": [overview], "highlight": highlight,
        "sections": [["História", research["date"]],
                     ["Instrumentação", research["instrumentation"]],
                     ["Forma", ", ".join(m["form"] for m in movements)],
                     ["Escuta", highlight],
                     ["Revisão", "Texto histórico candidato; traduções próprias preliminares. Conferir variantes, análise e reprodução antes de promover."]],
        "movements": movements,
        "recordings": [{"performer": "Netherlands Bach Society",
                        "description": "Página de referência; créditos e reprodução a confirmar.",
                        "url": research["recording"]["url"]}],
        "sources": sources,
    }
    patch = {"id": bwv, "status": "draft", "sources": sources, "study": study}
    validate_study(patch)
    return [patch]

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--candidates", type=Path, required=True)
    parser.add_argument("--output", type=Path, default=ROOT / "editorial-staging" / "review")
    parser.add_argument("--ids", type=int, nargs="+", choices=[80,147,211], default=[80,147,211])
    args = parser.parse_args()
    output = args.output.resolve()
    live = (ROOT / "data/studies").resolve()
    if output == live or live in output.parents:
        parser.error("Não escrever diretamente no acervo")
    _, _, catalog = read_const((ROOT / "index.html").read_text(encoding="utf-8"), "W")
    catalog, _ = load_batches(catalog, ROOT / "data/studies")
    pending = {w["id"] for w in catalog if not w.get("study")}
    if not set(args.ids) <= pending:
        parser.error("Há obra já estudada ou ausente do catálogo")
    output.mkdir(parents=True, exist_ok=True)
    results = []
    for bwv in dict.fromkeys(args.ids):
        target = output / f"review-bwv{bwv:03}.json"
        try:
            research = json.loads((ROOT / f"data/research/bwv{bwv:03}.json").read_text(encoding="utf-8"))
            candidate = json.loads((args.candidates / f"bwv-{bwv}.json").read_text(encoding="utf-8"))
            patch = assemble(research, candidate)
            with target.open("x", encoding="utf-8") as stream:
                json.dump(patch, stream, ensure_ascii=False, indent=2)
                stream.write("\n")
            results.append({"id": bwv, "status": "review_candidate", "path": str(target)})
        except (ValueError, KeyError, TypeError, OSError) as exc:
            results.append({"id": bwv, "status": "blocked", "reason": str(exc)})
    print(json.dumps(results, ensure_ascii=False, indent=2))
    if any(r["status"] == "blocked" for r in results):
        raise SystemExit(1)

if __name__ == "__main__":
    main()
