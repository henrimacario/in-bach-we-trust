"""Auditoria editorial indicativa, sem modificar fichas nem republicar textos de terceiros."""
import argparse
import json
import re
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from difflib import SequenceMatcher
from pathlib import Path
from urllib.parse import urlparse
from urllib.request import Request, urlopen
from editorial import read_const, load_batches, validate_study
from audit_libretti import normalize
from stage_bischof import Tables, clean, BASE

ROOT = Path(__file__).resolve().parent

def recording_kind(url):
    u = urlparse(url)
    host = (u.hostname or "").lower().removeprefix("www.")
    path = u.path.lower()
    if host in {"youtube.com", "youtu.be", "youtube-nocookie.com"}:
        return "video_reference" if (re.search(r"(?:[?&]v=)[A-Za-z0-9_-]{11}(?:&|$)", "?" + u.query)
             or (host == "youtu.be" and re.fullmatch(r"/[A-Za-z0-9_-]{11}/?",u.path))
             or re.fullmatch(r"/embed/[A-Za-z0-9_-]{11}/?",u.path)) else "video_browse"
    if host == "bach-cantatas.com" and re.search(r"/bwv\d+(?:-[^/]*)?\.htm",path):
        return "discography"
    if host == "bachvereniging.nl" and "/bwv/" in path:
        return "performer_page"
    if host == "bachipedia.org" and "/werke/" in path:
        return "performer_page"
    if host in {"spotify.com","open.spotify.com","music.apple.com","classical.music.apple.com"}:
        return "streaming_reference"
    if path.endswith((".ogg",".mp3",".flac",".wav")):
        return "audio_reference"
    return "other_reference"

def audit_recordings(studies):
    rows = []
    seen = defaultdict(set)
    for w in studies:
        bwv = w["id"]
        refs = []
        for r in w["study"]["recordings"]:
            kind = recording_kind(r["url"])
            refs.append({"url":r["url"],"kind":kind,"performer":r["performer"]})
            if kind in {"video_reference","performer_page","audio_reference"}:
                seen[r["url"]].add(bwv)
        rows.append({"id":bwv,"references":refs,
                     "has_specific_reference":any(r["kind"] in {"video_reference","performer_page","audio_reference","streaming_reference"} for r in refs)})
    return rows, [{"url":url,"ids":sorted(ids)} for url,ids in seen.items() if len(ids)>1]

def parse_historical(raw, bwv=None):
    parser=Tables()
    try:
        html=raw.decode("utf-8")
    except UnicodeDecodeError:
        html=raw.decode("cp1252")
    parser.feed(html)
    rows=[]
    for row in parser.rows:
        if len(row)<2:
            continue
        label=clean(row[0])
        m=re.match(r"^(\d+)\.\s*(.+)",label)
        if bwv==106:
            sub=re.match(r"^(2[a-d]|3[ab])\.\s*(.+)",label)
            if sub:
                number={"2a":2,"2b":3,"2c":4,"2d":5,"3a":6,"3b":7}[sub.group(1)]
            elif m and m.group(1) in ("1","4"):
                number=1 if m.group(1)=="1" else 8
            else:
                continue
        elif bwv==145:
            intro=re.match(r"^([ab])\.\s*(.+)",label)
            if intro:
                number={"a":1,"b":2}[intro.group(1)]
            elif m:
                number=int(m.group(1))+2
            else:
                continue
        elif m:
            number=int(m.group(1))
        else:
            continue
        rows.append((number,clean("\n".join(row[1:]))))
    if not rows or [i for i,_ in rows]!=list(range(1,len(rows)+1)):
        raise ValueError("Numeração da fonte não reconhecida")
    return rows

def dialogue_equivalent(edited, original):
    # Explicitly scoped to manually reviewed dialogues. Compare all sung tokens;
    # source and editorial voice labels and line order can differ.
    def tokens(s):
        s=re.sub(r"\[(?:Furcht|Hoffnung|Alt|Tenor|Bass|Sopran|SAT|Beide|Seele|Jesus)\]", "", s, flags=re.I)
        s=re.sub(r"(?im)^\s*(?:Alt|Tenor|Bass|Sopran|beide|Sopran, Alt, Tenor|Seele \(S\), Jesus \(B\))\s*$","",s)
        return Counter(normalize(s).split())
    return tokens(edited)==tokens(original)

def compare_originals(work, source):
    edited=work["study"]["movements"]
    if work["id"]==193 and len(edited)==7 and len(source)==6 and normalize(edited[5]["de"])=="text und musik nicht überliefert":
        source=source[:5]+[(6,None),(7,source[-1][1])]
    if len(edited)!=len(source):
        return {"id":work["id"],"status":"count_mismatch","editorial":len(edited),"source":len(source)}
    checks=[]
    for (i,original),m in zip(source,edited):
        if original is None:
            checks.append({"movement":i,"status":"documented_lacuna","similarity":None})
            continue
        a,b=normalize(m["de"]),normalize(original)
        if not b:
            status="instrumental_review"
            ratio=None
        elif a==b:
            status="normalized_match"
            ratio=1.0
        elif (work["id"],i) in {(60,3),(67,6),(152,6),(156,2),(158,2),(194,9)} and dialogue_equivalent(m["de"],original):
            status="presentation_match"
            ratio=1.0
        else:
            ratio=round(SequenceMatcher(None,a,b,autojunk=False).ratio(),4)
            status="minor_difference" if ratio>=.95 else "review_required"
        checks.append({"movement":i,"status":status,"similarity":ratio})
    return {"id":work["id"],"status":"normalized_match" if all(c["status"]=="normalized_match" for c in checks) else "review_required","movements":checks}

def fetch_compare(work):
    url=BASE+str(work["id"])+".html"
    try:
        req=Request(url,headers={"User-Agent":"InBachWeTrust editorial audit"})
        with urlopen(req,timeout=12) as res:
            actual=urlparse(res.geturl())
            if actual.scheme!="https" or actual.hostname!="sites.ualberta.ca":
                raise ValueError("Redirecionamento inesperado")
            raw=res.read(1_000_001)
        if len(raw)>1_000_000:
            raise ValueError("Resposta demasiado grande")
        originals = parse_historical(raw,work["id"])
        result = compare_originals(work,originals)
        by_number = dict(originals)
        for check in result.get("movements", []):
            if check["status"] != "minor_difference":
                continue
            n = check["movement"]
            source_text = by_number.get(n, "")
            if work["id"] == 193 and n == 7:
                source_text = by_number.get(6, "")
            edited = work["study"]["movements"][n-1]["de"]
            print("MINOR_DIFF " + json.dumps({"id":work["id"],"movement":n,"edited":edited,"source":source_text,"similarity":check["similarity"]},ensure_ascii=False,separators=(",",":")),flush=True)
        return result
    except Exception as exc:
        return {"id":work["id"],"status":"source_unavailable","reason":str(exc)}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output",type=Path,required=True)
    p.add_argument("--historical",action="store_true")
    p.add_argument("--expect-count",type=int)
    args=p.parse_args()
    _,_,catalog=read_const((ROOT/"index.html").read_text(encoding="utf-8"),"W")
    catalog,imported=load_batches(catalog,ROOT/"data/studies")
    studies=[w for w in catalog if w.get("study")]
    for w in studies:
        validate_study(w)
    recordings,shared=audit_recordings(studies)
    result={"scope":"Auditoria estrutural e comparação indicativa, não revisão filológica nem teste de playback.",
            "catalogued":len(catalog),"studies":len(studies),"movements":sum(len(w["study"]["movements"]) for w in studies),
            "pending":[w["id"] for w in catalog if not w.get("study")],
            "recording_kinds":dict(Counter(r["kind"] for w in recordings for r in w["references"])),
            "without_specific_reference":[w["id"] for w in recordings if not w["has_specific_reference"]],
            "shared_recording_urls":shared,"recordings":recordings}
    if args.historical:
        with ThreadPoolExecutor(max_workers=3) as executor:
            result["historical"]=list(executor.map(fetch_compare,studies))
        result["historical_counts"]=dict(Counter(x["status"] for x in result["historical"]))
        result["movement_comparison_counts"]=dict(Counter(m["status"] for x in result["historical"] for m in x.get("movements",[])))
        # Compact, actionable queue for the editorial finish; preserve distinctions
        # between source variants, instrumental movements and missing material.
        priority = {"review_required": 0, "count_mismatch": 0, "source_unavailable": 0,
                    "minor_difference": 1, "instrumental_review": 2, "documented_lacuna": 3}
        queue = []
        for row in result["historical"]:
            if row["status"] in ("count_mismatch", "source_unavailable"):
                queue.append({"id": row["id"], "movement": None, "status": row["status"]})
            for movement in row.get("movements", []):
                if movement["status"] in priority:
                    queue.append({"id": row["id"], **movement})
        result["historical_review_queue"] = sorted(
            queue, key=lambda x: (priority[x["status"]], x["id"], x["movement"] or 0))

    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    summary={k:v for k,v in result.items() if k not in ("historical","recordings")}
    print(json.dumps(summary,ensure_ascii=False,indent=2),flush=True)
    if args.expect_count is not None and (len(studies)!=args.expect_count or result["pending"]):
        raise SystemExit("Cobertura editorial divergente")

if __name__=="__main__":
    main()
