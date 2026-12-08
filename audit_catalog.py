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
    if host in {"spotify.com","open.spotify.com","music.apple.com"}:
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

def parse_historical(raw):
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
        m=re.match(r"^(\d+)\.\s*(.+)",clean(row[0]))
        if not m:
            continue
        rows.append((int(m.group(1)),clean("\n".join(row[1:]))))
    if not rows or [i for i,_ in rows]!=list(range(1,len(rows)+1)):
        raise ValueError("Numeração da fonte não reconhecida")
    return rows

def compare_originals(work, source):
    edited=work["study"]["movements"]
    if len(edited)!=len(source):
        return {"id":work["id"],"status":"count_mismatch","editorial":len(edited),"source":len(source)}
    checks=[]
    for (i,original),m in zip(source,edited):
        a,b=normalize(m["de"]),normalize(original)
        if not b:
            status="instrumental_review"
            ratio=None
        elif a==b:
            status="normalized_match"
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
        return compare_originals(work,parse_historical(raw))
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
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    summary={k:v for k,v in result.items() if k not in ("historical","recordings")}
    print(json.dumps(summary,ensure_ascii=False,indent=2),flush=True)
    if args.expect_count is not None and (len(studies)!=args.expect_count or result["pending"]):
        raise SystemExit("Cobertura editorial divergente")

if __name__=="__main__":
    main()
