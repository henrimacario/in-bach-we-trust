"""Localizar candidatos a concertos nas páginas institucionais já cadastradas.

Somente leitura. Não incorpora vídeos automaticamente. Metadados não comprovam
duração, conteúdo integral, disponibilidade regional ou direito de reprodução.
"""
import argparse
import json
import re
from collections import defaultdict, Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import urlparse, urlencode
from urllib.request import Request, urlopen
from html import unescape
from editorial import read_const, load_batches
from audit_catalog import recording_kind

ROOT=Path(__file__).resolve().parent
HOSTS={"bachipedia.org","bachvereniging.nl"}
CHANNELS={"bachipedia.org":{"bachstiftung","j. s. bach-stiftung","j.s. bach foundation"},
          "bachvereniging.nl":{"netherlands bach society"}}
VIDEO_PATTERN=re.compile(r"(?:youtube(?:-nocookie)?\.com/(?:embed/|watch\?v=)|youtu\.be/)([A-Za-z0-9_-]{11})(?![A-Za-z0-9_-])")
DATA_PATTERN=re.compile(r"""(?:data-(?:youtube-id|video-id|youtube)|["'](?:youtubeId|videoId)["'])\s*[=:]\s*["']([A-Za-z0-9_-]{11})["']""",re.I)

def get(url,limit):
    req=Request(url,headers={"User-Agent":"InBachWeTrust/1.0 educational concert discovery"})
    with urlopen(req,timeout=15) as response:
        data=response.read(limit+1)
        if len(data)>limit:
            raise ValueError("Resposta excede limite")
        return response.geturl(),data

def discover(pair):
    url,bwvs=pair
    row={"source":url,"ids":sorted(bwvs),"candidates":[]}
    host=(urlparse(url).hostname or "").removeprefix("www.")
    try:
        resolved,raw=get(url,3000000)
        if urlparse(resolved).scheme!="https" or (urlparse(resolved).hostname or "").removeprefix("www.") not in HOSTS:
            raise ValueError("Redirecionamento fora de fonte institucional")
        html=unescape(raw.decode("utf-8",errors="replace")).replace(r"\/","/")
        ids=sorted(set(VIDEO_PATTERN.findall(html)+DATA_PATTERN.findall(html)))
        row["found_ids"]=len(ids)
        for video in ids[:24]:
            vurl="https://www.youtube.com/watch?v="+video
            try:
                _,data=get("https://www.youtube.com/oembed?"+urlencode({"url":vurl,"format":"json"}),128000)
                meta=json.loads(data)
                title=meta.get("title","")
                author=meta.get("author_name","")
                title_ids={int(i) for i in re.findall(r"\bBWV\s*[:.]?\s*(\d+)\b",title,re.I)}
                if not title_ids.intersection(bwvs):
                    continue
                candidate={"video":video,"url":vurl,"title":title,"author":author,"matched_ids":sorted(title_ids.intersection(bwvs))}
                official=author.casefold().strip() in CHANNELS[host]
                partial=bool(re.search(r"\b(?:aria|movement|satz|chorale|choral|recitative|recitativo|workshop|reflexion|reflection|interview|introduction|lecture|trailer|excerpt|ausschnitt|choralbearbeitung|aria)\b",title,re.I))
                candidate["status"]="priority_review" if official and not partial else "manual_review"
                row["candidates"].append(candidate)
            except Exception:
                continue
        row["status"]="checked"
    except Exception as exc:
        row["status"]="unconfirmed"
        row["reason"]=str(exc)
    return row

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output",type=Path,required=True)
    args=p.parse_args()
    _,_,catalog=read_const((ROOT/"index.html").read_text(encoding="utf-8"),"W")
    catalog,_=load_batches(catalog,ROOT/"data/studies")
    sources=defaultdict(set)
    for w in catalog:
        if w.get("video") or not w.get("study"):
            continue
        for recording in w["study"]["recordings"]:
            url=recording["url"]
            if recording_kind(url)=="performer_page" and urlparse(url).scheme=="https":
                sources[url].add(w["id"])
    with ThreadPoolExecutor(max_workers=3) as ex:
        rows=list(ex.map(discover,sources.items()))
    results={"scope":"Candidatos somente para revisão. Não comprova gravação integral nem reprodução.","pages":len(rows),"page_status":dict(Counter(x["status"] for x in rows)),
             "candidate_works":sorted({i for row in rows for v in row["candidates"] if v["status"]=="priority_review" for i in v["matched_ids"]}),"results":rows}
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(results,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({k:v for k,v in results.items() if k!="results"},ensure_ascii=False),flush=True)
    for row in rows:
        if row["candidates"]:
            print("CONCERT_CANDIDATES "+json.dumps(row,ensure_ascii=False,separators=(",",":")),flush=True)
if __name__=="__main__":
    main()
