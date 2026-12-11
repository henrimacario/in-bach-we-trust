"""Validate the complementary studies against their published data in the prototype."""
import json
from pathlib import Path
from urllib.parse import urlsplit
from editorial import read_const

ROOT = Path(__file__).resolve().parent
def validate():
    html = (ROOT / "index.html").read_text(encoding="utf-8")
    _, _, main = read_const(html, "W")
    _, _, works = read_const(html, "SUPPLEMENTARY_WORKS")
    documented = json.loads((ROOT / "data/research/complementary-studies-lot-104.json").read_text(encoding="utf-8"))["works"]
    if works != documented:
        raise ValueError("Dados complementares divergem do manifesto editorial")
    ids = [str(w["id"]) for w in main]
    if len(ids) != 207 or len(set(ids)) != len(ids):
        raise ValueError("Inventário principal alterado")
    if {w["id"] for w in works} != {"11", "69a"} or len(works) != 2:
        raise ValueError("Inventário complementar inválido")
    if any(w["id"] in ids for w in works):
        raise ValueError("Colisão de identificadores")
    for w in works:
        expected = 11 if w["id"] == "11" else 6
        movements = w["movement_studies"]
        if len(movements) != expected or [m["number"] for m in movements] != list(range(1, expected+1)):
            raise ValueError("Sequência de movimentos inválida")
        for m in movements:
            for key in ("de", "pt", "en", "form", "voices", "listen", "source_number"):
                if not isinstance(m.get(key), str) or not m[key].strip():
                    raise ValueError(f"Campo ausente: BWV {w['id']}, movimento {m['number']}, {key}")
        for ref in w["sources"] + w["recordings"]:
            u = urlsplit(ref["url"])
            if u.scheme != "https" or not u.hostname:
                raise ValueError("URL de referência inválida")
    if next(w for w in works if w["id"] == "69a")["related_id"] != 69 or "69" not in ids:
        raise ValueError("Relação BWV 69/69a inválida")
    result = {"main_works": len(ids), "supplementary_works": len(works), "supplementary_movements": sum(len(w["movement_studies"]) for w in works), "scope": "integridade estrutural; não certifica filologia nem reprodução externa"}
    print(json.dumps(result, ensure_ascii=False))
    return result

if __name__ == "__main__":
    validate()
