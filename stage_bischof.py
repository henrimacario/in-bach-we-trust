"""Coleta alternativa dos libretos históricos de Bischof para revisão.

Não importa traduções de terceiros, não altera data/studies, não publica.
A estrutura da página deve ser conferida antes de aceitar os candidatos.
"""
import argparse
import hashlib
import json
import re
from html.parser import HTMLParser
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.parse import urlparse

COUNTS = {80:8,147:10,201:15,205:15,206:11,207:9,208:15,211:10,212:24,213:13}
BASE = "https://sites.ualberta.ca/~wfb/cantatas/"
class Tables(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.rows = []
        self.row = None
        self.cell = None
    def handle_starttag(self, tag, attrs):
        if tag == "tr":
            self.row = []
        elif tag in ("td","th") and self.row is not None:
            self.cell = []
        elif tag in ("br","p","div") and self.cell is not None:
            self.cell.append("\n")
    def handle_data(self, data):
        if self.cell is not None:
            self.cell.append(data)
    def handle_endtag(self, tag):
        if tag in ("p","div") and self.cell is not None:
            self.cell.append("\n")
        elif tag in ("td","th") and self.cell is not None and self.row is not None:
            self.row.append("".join(self.cell))
            self.cell = None
        elif tag == "tr" and self.row is not None:
            self.rows.append(self.row)
            self.row = None

def clean(s):
    return "\n".join(re.sub(r"[\t \u00a0]+"," ",line).strip() for line in s.splitlines() if line.strip())

def extract(raw, bwv):
    parser=Tables()
    try:
        html=raw.decode("utf-8")
    except UnicodeDecodeError:
        html=raw.decode("cp1252")
    parser.feed(html)
    movements=[]
    for row in parser.rows:
        if len(row)<2:
            continue
        label=clean(row[0])
        match=re.match(r"^(\d+)\.\s*(.+)",label)
        if not match:
            continue
        number=int(match.group(1))
        category=match.group(2).splitlines()[0]
        original=clean("\n".join(row[1:]))
        instrumental=bool(re.search(r"sinfonia|ouvert|intrada",category,re.I)) and not original
        if not original and not instrumental:
            raise ValueError(f"Texto ausente: {number}")
        movements.append({"number":str(number),"category":"instrumental" if instrumental else category,
                          "originals":[] if instrumental else [{"language":"de","text":original}]})
    if [int(m["number"]) for m in movements] != list(range(1,COUNTS[bwv]+1)):
        raise ValueError(f"Estrutura ou numeração inesperada: {len(movements)} movimentos")
    return {"id":bwv,"source":BASE+str(bwv)+".html","source_credits":"Walter F. Bischof — Bach Cantata Page",
            "sha256":hashlib.sha256(raw).hexdigest(),"stage":"source_candidate_only","movements":movements}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--ids",type=int,nargs="+",choices=sorted(COUNTS),default=list(COUNTS))
    p.add_argument("--output",type=Path,required=True)
    args=p.parse_args()
    args.output.mkdir(parents=True,exist_ok=True)
    results=[]
    for bwv in args.ids:
        try:
            req=Request(BASE+str(bwv)+".html",headers={"User-Agent":"InBachWeTrust editorial research"})
            with urlopen(req,timeout=15) as res:
                u=urlparse(res.geturl())
                if u.scheme!="https" or u.hostname!="sites.ualberta.ca":
                    raise ValueError("Redirecionamento inesperado")
                raw=res.read(1_000_001)
            if len(raw)>1_000_000:
                raise ValueError("Resposta demasiado grande")
            result=extract(raw,bwv)
            path=args.output/f"bwv-{bwv}.json"
            with path.open("x",encoding="utf-8") as f:
                json.dump(result,f,ensure_ascii=False,indent=2)
                f.write("\n")
            results.append({"id":bwv,"status":"candidate","movements":len(result["movements"])})
        except Exception as exc:
            results.append({"id":bwv,"status":"blocked","reason":str(exc)})
    (args.output/"report.json").write_text(json.dumps(results,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(results,ensure_ascii=False,indent=2))
    if any(r["status"]=="blocked" for r in results):
        raise SystemExit(1)

if __name__=="__main__":
    main()
