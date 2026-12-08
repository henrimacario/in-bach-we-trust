"""Verificação de disponibilidade de referências de gravação.
HTTP e metadados não equivalem a reprodução. Sem alterações automáticas no catálogo."""
import argparse
import json
import re
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode, urlparse
from urllib.request import Request, urlopen
from editorial import read_const, load_batches
from audit_catalog import recording_kind

ROOT=Path(__file__).resolve().parent
UA="InBachWeTrust/1.0 (educational reference verification)"

def probe(pair):
    url,ids=pair
    kind=recording_kind(url)
    row={"url":url,"ids":sorted(ids),"kind":kind}
    # YouTube oEmbed verifies only public metadata and not playback or licensing.
    target=("https://www.youtube.com/oembed?"+urlencode({"url":url,"format":"json"})) if kind=="video_reference" else url
    try:
        request=Request(target,headers={"User-Agent":UA,"Accept":"application/json" if kind=="video_reference" else "text/html,*/*"})
        with urlopen(request,timeout=12) as response:
            row["http_status"]=response.status
            row["resolved_url"]=response.geturl()
            if kind=="video_reference":
                meta=json.loads(response.read(128000))
                row["title"]=meta.get("title","")
                row["author_name"]=meta.get("author_name","")
                row["status"]="metadata_available" if row["title"] else "metadata_incomplete"
            else:
                row["status"]="http_available"
    except HTTPError as exc:
        row["http_status"]=exc.code
        row["status"]="access_restricted" if exc.code in (401,403,429,451) else "not_found" if exc.code in (404,410) else "http_error"
    except (URLError, TimeoutError, ValueError, OSError) as exc:
        row["status"]="unconfirmed"
        row["reason"]=str(exc)
    return row

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output",type=Path,required=True)
    args=p.parse_args()
    _,_,catalog=read_const((ROOT/"index.html").read_text(encoding="utf-8"),"W")
    catalog,_=load_batches(catalog,ROOT/"data/studies")
    urls=defaultdict(set)
    embedded=defaultdict(set)
    for w in catalog:
        for r in w.get("study",{}).get("recordings",[]):
            urls[r["url"]].add(w["id"])
        if w.get("video"):
            for v in [w["video"],*w.get("additional_videos",[])]:
                if not isinstance(v,(list,tuple)) or not v or not re.fullmatch(r"[A-Za-z0-9_-]{11}",v[0]):
                    raise ValueError(f"Invalid embedded video: BWV {w['id']}")
                url="https://www.youtube.com/watch?v="+v[0]
                urls[url].add(w["id"])
                embedded[url].add(w["id"])
    with ThreadPoolExecutor(max_workers=4) as ex:
        rows=list(ex.map(probe,urls.items()))
    for row in rows:
        row["embedded_ids"]=sorted(embedded.get(row["url"],set()))
        if row["status"]=="metadata_available":
            title=row.get("title","")
            ids={int(x) for x in re.findall(r"\bBWV\s*[:.]?\s*(\d+)\b",title,re.I)}
            row["bwv_title_ids"]=sorted(ids)
            row["title_bwv_check"]="unlabeled" if not ids else "match" if set(row["ids"]).issubset(ids) else "review"
            row["possible_single_movement"]=bool(re.search(r"\b(?:[IVX]+\.\s+(?:aria|recit|chor|duet|sinfonia)|movement\s+\d+|satz\s+\d+)",title,re.I))
        else:
            row["title_bwv_check"]="not_checked"
    result={"embedded_distinct_urls":len(embedded),"embedded_works":len(set().union(*embedded.values())) if embedded else 0,
            "embedded_status_counts":dict(Counter(x["status"] for x in rows if x["embedded_ids"])),
            "video_title_bwv_counts":dict(Counter(x["title_bwv_check"] for x in rows if x["kind"]=="video_reference")),
            "embedded_review":[{"url":x["url"],"ids":x["embedded_ids"],"status":x["status"],"title":x.get("title",""),"title_bwv_check":x["title_bwv_check"],"possible_single_movement":x.get("possible_single_movement",False)} for x in rows if x["embedded_ids"] and (x["status"]!="metadata_available" or x["title_bwv_check"]!="match" or x.get("possible_single_movement"))],
            "scope":"Disponibilidade HTTP e metadados públicos; não confirma obra, intérprete, incorporação, direitos nem reprodução integral. Erros de acesso não provam indisponibilidade ao usuário.","unique_urls":len(rows),"counts":dict(Counter(x["status"] for x in rows)),"results":rows}
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({k:v for k,v in result.items() if k!="results"},ensure_ascii=False),flush=True)
    for row in rows:
        print("RECORDING_CHECK "+json.dumps(row,ensure_ascii=False,separators=(",",":")),flush=True)

if __name__=="__main__":
    main()
