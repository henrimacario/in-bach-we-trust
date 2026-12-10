"""Amostragem pontual de reprodução real, no domínio público da beta.
Não faz teste em massa, não repete tentativas, não certifica disponibilidade universal.
Resultados dependem de conexão, consentimento, região e políticas do provedor."""
import json
from pathlib import Path
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout
from editorial import read_const, load_batches

ROOT = Path(__file__).resolve().parents[1]
BASE = "https://henrimacario.github.io/in-bach-we-trust/beta/"
# Pequena amostra de diferentes gravações e fontes editoriais.
SAMPLE = [1, 140]
HOSTS = ['www.youtube-nocookie.com','www.youtube.com']
CONTROL = ('M7lc1UVf-VE','Exemplo oficial da documentação IFrame API')
_, _, catalog = read_const((ROOT / "index.html").read_text(encoding="utf-8"), "W")
catalog, _ = load_batches(catalog, ROOT / "data/studies")
works = {w["id"]: w for w in catalog}
results = []
with sync_playwright() as p:
    browser = p.chromium.launch()
    for bwv, host in [(bwv,host) for bwv in [*SAMPLE,None] for host in HOSTS]:
        vid, credit = CONTROL if bwv is None else works[bwv]["video"]
        row = {"id": bwv, "video": vid, "credit": credit, "origin": BASE, "embed_host":host, "control":bwv is None}
        page = browser.new_page(viewport={"width": 1280, "height": 900})
        try:
            response = page.goto(BASE, wait_until="domcontentloaded", timeout=25000)
            if not response or not response.ok:
                raise RuntimeError("Beta inacessível")
            page.evaluate("""({vid,host}) => {
                window.__probe = {state:'loading', events:[]};
                const box=document.createElement('section');
                box.style.cssText='position:fixed;inset:12px auto auto 12px;z-index:9999;background:white;padding:10px;width:540px';
                const button=document.createElement('button');
                button.id='probe-start';button.textContent='Iniciar teste de reprodução';
                button.disabled=true;
                box.append(button);
                const iframe=document.createElement('iframe');
                iframe.width=520;iframe.height=300;
                iframe.referrerPolicy='strict-origin-when-cross-origin';
                iframe.allow='autoplay; encrypted-media; picture-in-picture; fullscreen';
                iframe.src='https://'+host+'/embed/'+encodeURIComponent(vid)+'?'+new URLSearchParams({origin:location.origin,enablejsapi:'1',autoplay:'0',rel:'0'});
                box.append(iframe);document.body.append(box);
                const probe=window.__probe;
                function init(){
                    try{
                        window.__probePlayer=new YT.Player(iframe,{events:{
                            onReady:e=>{probe.events.push('ready');probe.state='ready';button.disabled=false;button.onclick=()=>e.target.playVideo()},
                            onStateChange:e=>{probe.events.push('state:'+e.data);if(e.data===1)probe.state='playing'},
                            onAutoplayBlocked:()=>{probe.events.push('autoplay_blocked');probe.state='autoplay_blocked'},
                            onError:e=>{probe.events.push('error:'+e.data);probe.state='provider_error';probe.code=e.data}
                        }});
                    }catch(e){probe.state='api_error';probe.reason=String(e)}
                }
                if(window.YT?.Player)init();else{
                    const script=document.createElement('script');
                    script.src='https://www.youtube.com/iframe_api';
                    window.onYouTubeIframeAPIReady=init;
                    script.onerror=()=>{probe.state='api_error'};
                    document.head.append(script);
                }
            }""", {"vid":vid,"host":host})
            try:
                page.wait_for_function("['ready','provider_error','api_error'].includes(window.__probe.state)", timeout=18000)
                if page.evaluate("window.__probe.state") == "ready":
                    page.locator("#probe-start").click(timeout=5000)
                    page.wait_for_function("['playing','provider_error','autoplay_blocked','api_error'].includes(window.__probe.state)", timeout=18000)
                if page.evaluate("window.__probe.state") == "playing":
                    # Não basta o evento PLAYING: comprovar avanço de tempo e interromper o teste.
                    page.wait_for_function("window.__probePlayer.getCurrentTime() > 0.5 || window.__probe.state === 'provider_error'", timeout=8000)
                    row["seconds"] = page.evaluate("window.__probePlayer.getCurrentTime()")
                    page.evaluate("window.__probePlayer.pauseVideo()")
            except PlaywrightTimeout:
                row["timeout"] = True
            row.update(page.evaluate("window.__probe"))
            row["status"] = "playback_advanced" if row.get("seconds",0) > .5 and row.get("state") == "playing" else "provider_error" if row.get("state") == "provider_error" else "inconclusive"
        except Exception as exc:
            row.update(status="inconclusive", reason=str(exc)[:500])
        finally:
            page.close()
        results.append(row)
        print("LIVE_VIDEO_CHECK "+json.dumps(row, ensure_ascii=False), flush=True)
    browser.close()
out=ROOT/"audit/live-video-probe.json"
out.parent.mkdir(exist_ok=True)
out.write_text(json.dumps({"scope":"Comparação de modos oficiais de incorporação e vídeo de controle da documentação, no domínio HTTPS da beta. Não é certificação global nem tentativa de contornar restrição de titular.","results":results},ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
