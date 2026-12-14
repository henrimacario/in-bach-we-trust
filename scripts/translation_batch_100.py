"""Generate a separate, explicitly unreviewed translation preview for 100 cantatas.

Original libretto and the project's own preliminary English translation remain
unchanged. Translation models run locally in the CI job; output is not committed
or deployed. No API credentials are used.
"""
import argparse
import hashlib
import html
import json
import re
from pathlib import Path

IDS = [1, 2, 4, 5, 6, 7, 8, 9, 10, 12, 14, 17, 18, 19, 20, 21, 22, 23,
       24, 25, 26, 27, 28, 29, 30, 31, 33, 34, 35, 37, 38, 39, 42, 43, 44,
       45, 46, 47, 48, 49, 50, 51, 52, 54, 55, 56, 57, 58, 59, 60, 66, 67,
       68, 69, 70, 71, 72, 73, 74, 75, 76, 77, 78, 79, 80, 81, 82, 83, 84,
       85, 86, 87, 88, 89, 90, 92, 93, 94, 95, 96, 97, 98, 99, 100, 101,
       102, 103, 104, 105, 106, 107, 108, 109, 111, 112, 113, 114, 115, 116, 117]
MODELS = {"es": ("Helsinki-NLP/opus-mt-de-es", "de"),
          "ja": ("Helsinki-NLP/opus-mt-en-jap", "en")}
STATUS = "machine_draft_not_reviewed"


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def write_json(path, value):
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def load_catalog(path):
    text = Path(path).read_text(encoding="utf-8")
    works, _ = json.JSONDecoder().raw_decode(text.split("const W=", 1)[1])
    assert len(works) == 207 and all(w.get("study") for w in works)
    return {w["id"]: w for w in works}


def build_plan(index, output):
    works = load_catalog(index)
    assert len(IDS) == len(set(IDS)) == 100
    result = []
    for id_ in IDS:
        w = works[id_]
        moves = []
        for n, move in enumerate(w["study"]["movements"], 1):
            texts = {key: move[key].strip() for key in ("de", "pt", "en")}
            assert all(texts.values()), (id_, n)
            moves.append({"number": n, "title": move["title"], **texts})
        result.append({"id": id_, "title": w["title"], "occasion": w["occasion"],
                       "overview_pt": w["study"]["overview"], "movements": moves})
    out = {"status": "source_checked_not_translated", "works": result}
    assert sum(len(w["movements"]) for w in result) == 665
    write_json(output, out)
    print("Plan: 100 works / 665 movements, each with original, PT and EN.", flush=True)


def fingerprint(work):
    return hashlib.sha256(json.dumps(work["movements"], ensure_ascii=False, sort_keys=True).encode()).hexdigest()


def translate(plan_path, language, output):
    import torch
    from transformers import MarianMTModel, MarianTokenizer
    plan = read_json(plan_path)["works"]
    model_name, source = MODELS[language]
    torch.set_num_threads(min(4, torch.get_num_threads()))
    torch.manual_seed(0)
    tok = MarianTokenizer.from_pretrained(model_name)
    model = MarianMTModel.from_pretrained(model_name).eval()
    # Split on source lines only when needed, and never truncate source tokens.
    max_source = min(int(model.config.max_position_embeddings), 480)
    def split(text):
        groups, group = [], []
        for line in text.splitlines():
            if not line.strip():
                continue
            proposal = "\n".join(group + [line])
            if len(tok.encode(proposal)) > max_source:
                if group:
                    groups.append("\n".join(group))
                    group = []
                if len(tok.encode(line)) > max_source:
                    raise ValueError("Source line too long; manual segmentation required")
            group.append(line)
        if group:
            groups.append("\n".join(group))
        assert groups
        return groups
    results = []
    for work in plan:
        texts = [m[source] for m in work["movements"]]
        pieces = [split(t) for t in texts]
        flat = [p for segments in pieces for p in segments]
        outputs = []
        for start in range(0, len(flat), 8):
            inputs = tok(flat[start:start+8], return_tensors="pt", padding=True, truncation=False)
            with torch.inference_mode():
                generated = model.generate(**inputs, num_beams=3, max_new_tokens=480)
            for row in generated:
                # EOS required; reaching the length limit must not masquerade as a full movement.
                assert int(row[-1]) in (tok.eos_token_id, tok.pad_token_id)
            outputs += [x.strip() for x in tok.batch_decode(generated, skip_special_tokens=True)]
        joined = []
        pos = 0
        for segments in pieces:
            t = "\n".join(outputs[pos:pos+len(segments)])
            assert t.strip(), (work["id"], language)
            if language == "ja":
                assert re.search(r"[\u3040-\u30ff\u3400-\u9fff]", t), (work["id"], "not Japanese")
            joined.append(t)
            pos += len(segments)
        assert len(joined) == len(work["movements"]) and pos == len(outputs)
        results.append({"id": work["id"], "source_sha256": fingerprint(work), "texts": joined})
        write_json(output, {"status": STATUS, "language": language, "model": model_name,
                            "source_language": source, "works": results})
        print(f"{language}: BWV {work['id']} ({len(results)}/{len(plan)})", flush=True)
    assert len(results) == 100


def merge(plan_path, spanish_path, japanese_path, index_path, out_path):
    plan = read_json(plan_path)["works"]
    drafts = {}
    for lang, path in (("es", spanish_path), ("ja", japanese_path)):
        data = read_json(path)
        assert data["status"] == STATUS and data["language"] == lang
        assert data["model"] == MODELS[lang][0]
        indexed = {w["id"]: w for w in data["works"]}
        assert len(data["works"]) == len(indexed) == 100 and set(indexed) == set(IDS)
        for w in plan:
            row = indexed[w["id"]]
            assert row["source_sha256"] == fingerprint(w)
            assert len(row["texts"]) == len(w["movements"])
            assert all(t.strip() for t in row["texts"])
            drafts.setdefault(str(w["id"]), {})[lang] = row["texts"]
    index = Path(index_path).read_text(encoding="utf-8")
    # Check the source version again before attaching drafts.
    works = load_catalog(index_path)
    for w in plan:
        current = {"movements": [{"number": n, "title": m["title"],
                     **{key: m[key].strip() for key in ("de", "pt", "en")}}
                   for n, m in enumerate(works[w["id"]]["study"]["movements"], 1)]}
        assert fingerprint(w) == fingerprint(current), w["id"]
    marker = "function localeRoute(){"
    assert index.count(marker) == 1
    payload = json.dumps(drafts, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    notice = ("const LOCALE_BATCH_DRAFTS=" + payload + ";\n"
              "const LOCALE_BATCH_NOTICE={es:'Traducción automática preliminar del alemán, sin revisión editorial. "
              "Consulte el original; no es una edición crítica.',ja:'英語の暫定訳を介した機械翻訳です。"
              "編集者による確認はまだ行われていません。原文をご参照ください。'};\n")
    index = index.replace(marker, notice + marker)
    anchor = "seasonal?.texts?.[n-1]||'';"
    assert index.count(anchor) == 1
    index = index.replace(anchor, "seasonal?.texts?.[n-1]||LOCALE_BATCH_DRAFTS[w.id]?.[SITE_LOCALE]?.[n-1]||'';")
    anchor = "  if(seasonal){host.insertAdjacentHTML"
    assert index.count(anchor) == 1
    index = index.replace(anchor,
        "  if(LOCALE_BATCH_DRAFTS[w.id]?.[SITE_LOCALE]&&!seasonal&&!pilot){"
        "host.insertAdjacentHTML('beforeend','<aside class=\"locale-notice\" data-machine-draft=\"true\">'+"
        "esc(LOCALE_BATCH_NOTICE[SITE_LOCALE])+'</aside>');}\n" + anchor)
    # Place a clear warning before the translation as well.
    anchor = "esc(l.translation)+'</div><div class=\"poem\">'"
    assert index.count(anchor) == 1
    index = index.replace(anchor, "esc(l.translation)+(LOCALE_BATCH_DRAFTS[w.id]?.[SITE_LOCALE]&&!seasonal&&!pilot?"
        "' · '+esc(SITE_LOCALE==='es'?'Borrador automático':'機械翻訳・未校閲'):'')+'</div><div class=\"poem\">'")
    assert "noindex,nofollow" in index
    out = Path(out_path)
    out.write_text(index, encoding="utf-8")
    write_json(out.parent/"translation-batch-status.json", {
        "status": STATUS, "works": len(plan), "movements": sum(len(w["movements"]) for w in plan),
        "translations": sum(len(w["movements"]) for w in plan)*2,
        "ids": IDS, "models": MODELS, "introductory_studies": "not_generated",
        "published": False})
    print("Separate draft preview: 100 works / 665 movements / 1330 automatic translations.", flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="command", required=True)
    a = sub.add_parser("plan")
    a.add_argument("--index", required=True); a.add_argument("--output", required=True)
    a = sub.add_parser("translate")
    a.add_argument("--plan", required=True); a.add_argument("--language", choices=MODELS, required=True)
    a.add_argument("--output", required=True)
    a = sub.add_parser("merge")
    for field in ("plan", "spanish", "japanese", "index", "output"):
        a.add_argument("--"+field, required=True)
    args = vars(p.parse_args())
    cmd = args.pop("command")
    if cmd == "plan":
        build_plan(args["index"], args["output"])
    elif cmd == "translate":
        translate(args["plan"], args["language"], args["output"])
    else:
        merge(args["plan"], args["spanish"], args["japanese"], args["index"], args["output"])
