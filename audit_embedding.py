"""Auditoria de sinais públicos de incorporação. Não solicita playback nem usa API privada.
Respostas HTTP e sinais de playability não certificam reprodução no navegador do usuário."""
import argparse
import json
import re
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
from urllib.parse import urlencode
from editorial import read_const, load_batches

ROOT=Path(__file__).resolve().parent
REFERER="https://henrimacario.github.io/in-bach-we-trust/beta/"
UA="InBachWeTrust/1.0 (educational embed link verification)"
DECODER=json.JSONDecoder()

def classify(body):
    # Apenas sinais inequívocos da resposta inicial, não textos genéricos da página.
    for pattern in (r'"playabilityStatus"\s*:\s*(\{)', r'ytInitialPlayerResponse\s*=\s*(\{)'):
        for match in re.finditer(pattern,body):
            try:
                value,_=DECODER.raw_decode(body[match.start(1):])
            except (ValueError,TypeError):
                continue
            if not isinstance(value,dict):
                continue
            info=value.get("playabilityStatus",value)
            if not isinstance(info,dict) or not isinstance(info.get("status"),str):
                continue
            state=info["status"]
            reason=str(info.get("reason",""))[:400]
            can_embed=info.get("playableInEmbed")
            result={"provider_status":state,"reason":reason,"playable_in_embed":can_embed}
            if can_embed is False:
                result["status"]="embed_restriction_signal"
            elif state=="OK":
                result["status"]="positive_signal_not_playback"
            elif state in {"ERROR","UNPLAYABLE","LOGIN_REQUIRED","AGE_CHECK_REQUIRED","CONTENT_CHECK_REQUIRED","LIVE_STREAM_OFFLINE"}:
                result["status"]="provider_restriction_or_context_signal"
            else:
                result["status"]="inconclusive"
            return result
    return {"status":"inconclusive","reason":"Sem informação de playability interpretável na resposta pública."}

def probe(pair):
    vid,ids=pair
    url="https://www.youtube-nocookie.com/embed/"+vid+"?"+urlencode({"origin":"https://henrimacario.github.io","enablejsapi":1})
    row={"video":vid,"ids":sorted(ids),"url":url}
    try:
        request=Request(url,headers={"User-Agent":UA,"Referer":REFERER,"Accept":"text/html"})
        with urlopen(request,timeout=10) as response:
            row["http_status"]=response.status
            row.update(classify(response.read(2500000).decode("utf-8","replace")))
    except HTTPError as exc:
        row.update(http_status=exc.code,status="http_access_error",reason="HTTP "+str(exc.code)+"; não prova indisponibilidade para o visitante.")
    except (URLError,TimeoutError,OSError,ValueError) as exc:
        row.update(status="inconclusive",reason=str(exc)[:400])
    return row

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output",type=Path,required=True)
    args=p.parse_args()
    _,_,catalog=read_const((ROOT/"index.html").read_text(encoding="utf-8"),"W")
    catalog,_=load_batches(catalog,ROOT/"data/studies")
    videos=defaultdict(set)
    for w in catalog:
        if w.get("video"):
            for v in [w["video"],*w.get("additional_videos",[])]:
                if re.fullmatch(r"[A-Za-z0-9_-]{11}",v[0]):
                    videos[v[0]].add(w["id"])
    with ThreadPoolExecutor(max_workers=3) as ex:
        rows=list(ex.map(probe,videos.items()))
    result={"scope":"Sinais HTTP/HTML de incorporação, sem iniciar reproduções. Resultado depende do ambiente da auditoria; não certificar playback nem remover automaticamente.","videos":len(rows),"counts":dict(Counter(r["status"] for r in rows)),"results":rows}
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({k:v for k,v in result.items() if k!="results"},ensure_ascii=False),flush=True)
    for r in rows:
        print("EMBED_CHECK "+json.dumps(r,ensure_ascii=False,separators=(",",":")),flush=True)

if __name__=="__main__":
    main()
