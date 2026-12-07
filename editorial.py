"""Importação determinística de fichas editoriais por lote, sem alterar o protótipo original."""
import copy
import json
from pathlib import Path
from urllib.parse import urlparse

REQUIRED = ("subtitle", "facts", "overview_title", "overview", "highlight", "sections", "movements", "recordings", "sources")
MOVEMENT_FIELDS = ("title", "form", "voices", "analysis", "listen", "de", "pt", "en")
ALLOWED = {"id", "study", "status", "sources", "video", "video_reference", "additional_videos", "catalogue_note", "mood"}

def read_const(html, name):
    prefix = "const " + name + "="
    start = html.index(prefix) + len(prefix)
    value, length = json.JSONDecoder().raw_decode(html[start:])
    return start, start + length, value

def nonempty(value):
    return isinstance(value, str) and bool(value.strip())

def validate_source(source, bwv):
    if not isinstance(source, dict) or not nonempty(source.get("title")) or not nonempty(source.get("url")):
        raise ValueError(f"BWV {bwv}: referência incompleta")
    url = urlparse(source["url"])
    if url.scheme not in ("http", "https") or not url.hostname:
        raise ValueError(f"BWV {bwv}: URL inválida")

def validate_study(work):
    bwv = work["id"]
    study = work.get("study")
    if not isinstance(study, dict) or any(not study.get(key) for key in REQUIRED):
        raise ValueError(f"BWV {bwv}: ficha incompleta")
    for key in ("subtitle", "overview_title", "highlight"):
        if not nonempty(study[key]):
            raise ValueError(f"BWV {bwv}: campo textual inválido: {key}")
    if not isinstance(study["overview"], list) or not all(map(nonempty, study["overview"])):
        raise ValueError(f"BWV {bwv}: visão geral inválida")
    for key in ("facts", "sections"):
        entries = study[key]
        if not isinstance(entries, list) or any(
            not isinstance(pair, list) or len(pair) != 2 or not all(map(nonempty, pair))
            for pair in entries
        ):
            raise ValueError(f"BWV {bwv}: pares editoriais inválidos: {key}")
    for key in ("movements", "sources", "recordings"):
        if not isinstance(study[key], list):
            raise ValueError(f"BWV {bwv}: lista inválida: {key}")
    for n, movement in enumerate(study["movements"], 1):
        if not isinstance(movement, dict) or any(not nonempty(movement.get(key)) for key in MOVEMENT_FIELDS):
            raise ValueError(f"BWV {bwv}/{n}: movimento incompleto")
    for source in study["sources"]:
        validate_source(source, bwv)
    for recording in study["recordings"]:
        if not isinstance(recording, dict) or not all(
            nonempty(recording.get(k)) for k in ("performer", "description", "url")
        ):
            raise ValueError(f"BWV {bwv}: referência de gravação incompleta")
        validate_source({"title": recording["performer"], "url": recording["url"]}, bwv)

def load_batches(catalog, directory):
    output = copy.deepcopy(catalog)
    by_id = {w["id"]: w for w in output}
    if len(by_id) != len(output):
        raise ValueError("Identificadores BWV duplicados no catálogo")
    imported = set()
    for path in sorted(Path(directory).glob("*.json")):
        batch = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(batch, list):
            raise ValueError(f"{path}: esperado array de fichas")
        for patch in batch:
            if not isinstance(patch, dict) or not {"id", "study", "status"} <= patch.keys() or patch.keys() - ALLOWED:
                raise ValueError(f"{path}: campos inválidos")
            bwv = patch["id"]
            if type(bwv) is not int or bwv not in by_id or bwv in imported:
                raise ValueError(f"{path}: BWV inexistente ou duplicada: {bwv}")
            if by_id[bwv].get("study"):
                raise ValueError(f"{path}: tentativa de sobrescrever estudo existente: {bwv}")
            if patch["status"] != "draft":
                raise ValueError(f"{path}: apenas estudo preliminar permitido")
            candidate = {**by_id[bwv], **copy.deepcopy(patch)}
            validate_study(candidate)
            # Preservar referências bibliográficas existentes e acrescentar as novas.
            merged_sources = {}
            for sources in (by_id[bwv].get("sources", []), candidate.get("sources", []), candidate["study"]["sources"]):
                if not isinstance(sources, list):
                    raise ValueError(f"BWV {bwv}: lista inválida: sources")
                for source in sources:
                    validate_source(source, bwv)
                    merged_sources.setdefault(source["url"], source)
            candidate["sources"] = list(merged_sources.values())
            candidate["study"]["sources"] = candidate["sources"]
            by_id[bwv].update(candidate)
            imported.add(bwv)
    return output, sorted(imported)

def compile_catalog(html, directory):
    start, end, catalog = read_const(html, "W")
    catalog, imported = load_batches(catalog, directory)
    # Evita que conteúdo de dados feche a tag script do protótipo.
    serialized = json.dumps(catalog, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    result = html[:start] + serialized + html[end:]
    studies = [w for w in catalog if w.get("study")]
    pending = [{"id": w["id"], "title": w["title"], "occasion": w.get("occasion"), "genre": w.get("genre"), "catalogue_note": w.get("catalogue_note")} for w in catalog if not w.get("study")]
    report = {"catalogued": len(catalog), "studies_preliminary": len(studies), "movements": sum(len(w["study"]["movements"]) for w in studies), "batch_ids": imported, "pending": pending, "scope": "Integridade estrutural; não equivale a revisão especializada nem validação de reprodução."}
    return result, report
