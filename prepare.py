"""Prepare somente mídias autorizadas, verificando tamanho e SHA-1."""
import hashlib, json, shutil, time, argparse
from editorial import compile_catalog
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.parse import urlparse
from urllib.error import HTTPError
from media_cache import read_verified, store_verified
from published_media import recover
ROOT=Path(__file__).resolve().parent
p=argparse.ArgumentParser()
p.add_argument('--offline',action='store_true')
p.add_argument('--strict',action='store_true',help='falhar se qualquer mídia obrigatória não for verificada')
args=p.parse_args()
html=(ROOT/'index.html').read_text(encoding='utf-8')
html,editorial_report=compile_catalog(html,ROOT/'data/studies')
def read_const(name):
    start=html.index('const '+name+'=')+len('const '+name+'=')
    value,n=json.JSONDecoder().raw_decode(html[start:])
    return start,start+n,value
_,_,manifest=read_const('MEDIA_MANIFEST')
out=ROOT/'dist'
shutil.rmtree(out,ignore_errors=True)
(out/'media').mkdir(parents=True)
def valid(data,m):
    return len(data)==m['bytes'] and hashlib.sha1(data).hexdigest()==m['sha1']
cache=ROOT/'.media-cache'
rate_limited=False
def obtain(pair):
    global rate_limited
    key,m=pair
    assert Path(key).name==key and urlparse(m['url']).hostname=='upload.wikimedia.org'
    local=ROOT/'media'/key
    if local.is_file() and valid(local.read_bytes(),m):
        shutil.copyfile(local,out/'media'/key)
        return key,True,'original fornecido e verificado'
    data=read_verified(cache,m)
    if data is not None:
        (out/'media'/key).write_bytes(data)
        return key,True,'cache verificado'
    if args.offline:return key,False,'modo offline'
    recovered=recover(key,m)
    if recovered is not None:
        data,origin=recovered
        store_verified(cache,m,data)
        (out/'media'/key).write_bytes(data)
        return key,True,'cópia da distribuição do projeto verificada: '+origin
    if rate_limited:return key,False,'download suspenso após HTTP 429; usar cache ou tentar em execução posterior'
    for attempt in range(3):
        try:
            req=Request(m['url'],headers={'User-Agent':'InBachWeTrust/0.1 (educational prototype; https://github.com/henrimacario/in-bach-we-trust)'})
            with urlopen(req,timeout=45) as response:
                if urlparse(response.geturl()).hostname!='upload.wikimedia.org':
                    raise ValueError('origem inesperada')
                data=response.read(m['bytes']+1)
            if not valid(data,m):raise ValueError('tamanho ou SHA-1 divergente')
            store_verified(cache,m,data)
            (out/'media'/key).write_bytes(data)
            return key,True,'download verificado'
        except HTTPError as e:
            error=str(e)
            if e.code == 429:
                rate_limited=True
                return key,False,error+'; sem novas tentativas nesta execução'
            if 400 <= e.code < 500:
                return key,False,error
            time.sleep(attempt+1)
        except Exception as e:
            error=str(e)
            time.sleep(attempt+1)
    return key,False,error
results=[obtain(pair) for pair in manifest.items()]
local={k:'media/'+k for k,ok,msg in results if ok}
a,b,_=read_const('LOCAL_MEDIA')
html=html[:a]+json.dumps(local)+html[b:]
(out/'index.html').write_text(html,encoding='utf-8')
(out/'acervo-status.json').write_text(json.dumps(editorial_report,ensure_ascii=False,indent=2),encoding='utf-8')
print(f"Acervo: {editorial_report['studies_preliminary']}/{editorial_report['catalogued']} estudos preliminares; {editorial_report['movements']} movimentos.")
(out/'.nojekyll').touch()
report=[{'arquivo':k,'verificado':ok,'detalhe':msg,'fonte':manifest[k]['source'],'licenca':manifest[k]['license']} for k,ok,msg in results]
(out/'midias-status.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
for r in report: print(r['arquivo'],r['verificado'],r['detalhe'])
print(f'{len(local)}/{len(manifest)} mídias verificadas; reprodução ainda precisa ser testada.')

if args.strict and len(local)!=len(manifest):
    raise SystemExit('Publicação bloqueada: mídias obrigatórias ausentes ou inválidas.')
