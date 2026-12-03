"""Prepare somente mídias autorizadas, verificando tamanho e SHA-1."""
import hashlib, json, shutil, time, argparse
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.parse import urlparse
from concurrent.futures import ThreadPoolExecutor
ROOT=Path(__file__).resolve().parent
p=argparse.ArgumentParser()
p.add_argument('--offline',action='store_true')
p.add_argument('--require-audio',action='store_true',help='Falhar se algum movimento estiver indisponível')
args=p.parse_args()
html=(ROOT/'index.html').read_text(encoding='utf-8')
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
def obtain(pair):
    key,m=pair
    assert Path(key).name==key and urlparse(m['url']).hostname=='upload.wikimedia.org'
    local=ROOT/'media'/key
    if local.is_file() and valid(local.read_bytes(),m):
        shutil.copyfile(local,out/'media'/key)
        return key,True,'original fornecido e verificado'
    if key == 'bwv140-1.ogg':
        parts = [ROOT / 'media' / f'original-part-{i:02}' for i in range(12)]
        if all(part.is_file() for part in parts):
            original = b''.join(part.read_bytes() for part in parts)
            if valid(original,m):
                (out/'media'/key).write_bytes(original)
                return key,True,'original remontado e verificado'
    if args.offline:return key,False,'modo offline'
    for attempt in range(3):
        try:
            req=Request(m['url'],headers={'User-Agent':'InBachWeTrust/0.1 (educational prototype; https://github.com/henrimacario/in-bach-we-trust)'})
            with urlopen(req,timeout=45) as response:
                if urlparse(response.geturl()).hostname!='upload.wikimedia.org':
                    raise ValueError('origem inesperada')
                data=response.read(m['bytes']+1)
            if not valid(data,m):raise ValueError('tamanho ou SHA-1 divergente')
            (out/'media'/key).write_bytes(data)
            return key,True,'download verificado'
        except Exception as e:
            error=str(e)
            time.sleep(attempt+1)
    return key,False,error
with ThreadPoolExecutor(max_workers=2) as pool:
    results=list(pool.map(obtain,manifest.items()))
local={k:'media/'+k for k,ok,msg in results if ok}
a,b,_=read_const('LOCAL_MEDIA')
html=html[:a]+json.dumps(local)+html[b:]
(out/'index.html').write_text(html,encoding='utf-8')
(out/'.nojekyll').touch()
report=[{'arquivo':k,'verificado':ok,'detalhe':msg,'fonte':manifest[k]['source'],'licenca':manifest[k]['license']} for k,ok,msg in results]
(out/'midias-status.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
for r in report: print(r['arquivo'],r['verificado'],r['detalhe'])
print(f'{len(local)}/{len(manifest)} mídias verificadas; reprodução ainda precisa ser testada.')

if args.require_audio and any(not ok and manifest[key]['type'].startswith('audio/') for key,ok,_ in results):
    p.exit(1, 'Build incompleto: falta áudio obrigatório da BWV 140.\n')
