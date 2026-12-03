"""Homologação em Chromium com mídias reais produzidas pelo prepare.py.
Não afirma reprodução de vídeo de terceiros: verifica apenas incorporação e fallback.
"""
import json
import os
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parents[1]
BASE = os.environ.get("IBWT_BASE_URL", "http://127.0.0.1:8000/")
report = json.loads((ROOT / "dist/midias-status.json").read_text(encoding="utf-8"))
assert len(report) >= 7 and all(x["verificado"] for x in report), report
assert {x["arquivo"] for x in report if x["arquivo"].endswith(".ogg")} >= {f"bwv140-{i}.ogg" for i in range(1, 8)}
with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=os.environ.get("IBWT_CHROMIUM_EXECUTABLE"))
    page = browser.new_page(viewport={"width": 1440, "height": 900})
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.goto(BASE, wait_until="domcontentloaded")
    expect(page.locator("header .brand")).to_be_visible()
    expect(page.locator("#home")).to_be_visible()
    page.locator("header a[href='#catalog']").click()
    expect(page.locator("#catalog")).to_be_visible()
    page.locator("#catalogSearch").fill("Wachet auf")
    expect(page.locator("#catalogWorks a[href^='#bwv/140']").first).to_be_visible()
    page.locator("#catalogSearch").fill("zzzzsemresultadoszzzz")
    expect(page.locator("#catalogWorks")).to_contain_text("Nenhuma cantata encontrada")
    page.goto(BASE + "#detail", wait_until="domcontentloaded")
    expect(page.locator("#detailBody")).to_contain_text("Obra não encontrada")
    page.goto(BASE + "#bwv/140", wait_until="domcontentloaded")
    expect(page.locator("#detail")).to_be_visible()
    for title in ["Visão geral", "Estudo", "Movimentos", "Texto & tradução", "Gravações", "Fontes & partituras"]:
        tab = page.get_by_role("tab", name=title, exact=True)
        tab.click()
        expect(page.get_by_role("tab", name=title, exact=True)).to_have_attribute("aria-selected", "true")
        expect(page.locator("#tabContent")).to_be_visible()
    page.goto(BASE + "#calendar", wait_until="domcontentloaded")
    expect(page.locator("#calendarWheel svg")).to_be_visible()
    page.goto(BASE + "#listen/140", wait_until="domcontentloaded")
    expect(page.locator("#listen")).to_be_visible()
    diagnostic = page.locator("#listenBody a[href='midias-status.json']")
    expect(diagnostic).to_be_visible()
    diagnostic_response = page.request.get(BASE + "midias-status.json")
    assert diagnostic_response.ok and all(x["verificado"] for x in diagnostic_response.json())
    audio = page.locator("#nativeAudio")
    for i in range(1, 8):
        page.get_by_role("button", name=f"Reproduzir movimento {i}", exact=True).first.click()
        expect(page.locator("#player")).to_have_class("player open")
        page.wait_for_function("""i => {
            const a = document.querySelector('#nativeAudio');
            return a.currentSrc.endsWith('/media/bwv140-'+i+'.ogg')
                && a.readyState >= 2 && Number.isFinite(a.duration) && a.duration > 0
                && !a.paused && a.currentTime > 0.3 && !a.error;
        }""", arg=i, timeout=30000)
        print(f"BWV 140/{i}: áudio local avançou; duração {audio.evaluate('(a) => a.duration'):.2f}s", flush=True)
        response = page.request.get(BASE + f"media/bwv140-{i}.ogg", headers={"Range": "bytes=0-31"})
        assert response.status in (200, 206), response.status
        assert "audio/ogg" in response.headers.get("content-type", ""), response.headers
    audio.evaluate("(a) => a.pause()")
    assert audio.evaluate("(a) => a.paused")
    audio.evaluate("(a) => a.play()")
    page.wait_for_function("!document.querySelector('#nativeAudio').paused")
    page.locator("#prevTrack").click()
    page.wait_for_function("document.querySelector('#nativeAudio').currentSrc.endsWith('/media/bwv140-6.ogg') && document.querySelector('#nativeAudio').currentTime > 0.3")
    page.locator("#nextTrack").click()
    page.wait_for_function("document.querySelector('#nativeAudio').currentSrc.endsWith('/media/bwv140-7.ogg') && document.querySelector('#nativeAudio').currentTime > 0.3")
    page.locator("header a[href='#catalog']").click()
    expect(page.locator("#catalog")).to_be_visible()
    assert audio.evaluate("(a) => !a.paused"), "Player deve continuar durante navegação"
    page.locator("#closePlayer").click()
    assert audio.evaluate("(a) => a.paused")
    page.goto(BASE + "#listen/140", wait_until="domcontentloaded")
    # Induzir indisponibilidade do provedor para verificar a alternativa.
    page.route("https://www.youtube.com/iframe_api", lambda route: route.abort())
    page.route("https://www.youtube-nocookie.com/**", lambda route: route.abort())
    page.get_by_role("button", name="Concerto oficial", exact=False).first.click()
    expect(page.locator("iframe[data-bach-video]")).to_have_attribute("src", __import__("re").compile(r"^https://www\.youtube-nocookie\.com/embed/"))
    expect(page.get_by_role("link", name="abra a fonte original", exact=False)).to_be_visible()
    expect(page.locator("#roomVideo [role=status]")).to_contain_text("Não foi possível verificar")
    expect(page.get_by_role("button", name="Ouvir áudio aberto", exact=True)).to_be_visible()
    expect(page.locator("iframe[data-bach-video]")).to_have_attribute("referrerpolicy", "strict-origin-when-cross-origin")
    page.locator("header nav a[href='#home']").click()
    expect(page.locator("iframe[data-bach-video]")).to_have_count(0)
    # Percurso editorial Advento/Natal e nova ficha de estudo.
    page.goto(BASE + "#home", wait_until="domcontentloaded")
    expect(page.locator("#seasonalWorks .work")).to_have_count(8)
    for bwv in [61, 62, 36, 132, 63, 91, 110, 40]:
        expect(page.locator(f"#seasonalWorks a[href='#bwv/{bwv}']")).to_be_visible()
    page.locator("#seasonalWorks a[href='#bwv/40']").click()
    expect(page.locator("#detailBody h1")).to_contain_text("Darzu ist erschienen")
    for title in ["Visão geral", "Estudo", "Movimentos", "Texto & tradução", "Gravações", "Fontes & partituras"]:
        page.get_by_role("tab", name=title, exact=True).click()
        expect(page.locator("#tabContent")).to_be_visible()
    page.get_by_role("tab", name="Texto & tradução", exact=True).click()
    expect(page.locator(".anatomy button")).to_have_count(8)
    for i in range(8):
        page.locator(".anatomy button").nth(i).click()
        assert page.locator(".poem-box .poem").first.inner_text().strip()
        assert page.locator(".poem-box .poem").nth(1).inner_text().strip()
    page.get_by_label("Idioma da tradução").select_option("en")
    expect(page.locator(".poem-box .poem").nth(1)).to_contain_text("Jesus")
    page.get_by_label("Idioma da tradução").select_option("pt")
    page.goto(BASE + "#listen/40", wait_until="domcontentloaded")
    expect(page.locator("#listenBody h2").first).to_contain_text("Darzu ist erschienen")
    expect(page.locator("#listenBody a[href='https://www.youtube.com/watch?v=vLDTvI1RrgI']").first).to_be_visible()
    page.goto(BASE + "#calendar", wait_until="domcontentloaded")
    page.locator("#seasonButtons button").filter(has_text="Natal").first.click()
    page.locator("#calendarPanel .occasion").filter(has_text="2º dia de Natal").click()
    expect(page.locator("#calendarPanel a[href^='#bwv/40']").first).to_be_visible()
    print("Percurso Advento/Natal e BWV 40: links, abas, oito movimentos e calendário verificados.", flush=True)
    # Homologação de todas as fichas editoriais, sem confundir presença de campos com revisão acadêmica.
    catalog_text = (ROOT / "dist/index.html").read_text(encoding="utf-8")
    catalog = json.JSONDecoder().raw_decode(catalog_text.split("const W=", 1)[1])[0]
    assert len({w["id"] for w in catalog}) == len(catalog), "BWV duplicado"
    studies = [w for w in catalog if w.get("study")]
    assert len(studies) >= 13, "Regressão no acervo editorial"
    for w in studies:
        study = w["study"]
        assert all(study.get(key) for key in ["subtitle", "facts", "overview_title", "overview", "highlight", "sections", "movements", "recordings", "sources"]), w["id"]
        for m in study["movements"]:
            assert all(isinstance(m.get(key), str) and m[key].strip() for key in ["title", "form", "voices", "analysis", "listen", "de", "pt", "en"]), (w["id"], m.get("title"))
        page.goto(BASE + f"#bwv/{w['id']}", wait_until="domcontentloaded")
        expect(page.locator("#detail")).to_be_visible()
        page.get_by_role("tab", name="Texto & tradução", exact=True).click()
        expect(page.locator(".anatomy button")).to_have_count(len(study["movements"]))
        for n in range(len(study["movements"])):
            page.locator(".anatomy button").nth(n).click()
            assert page.locator(".poem-box .poem").first.inner_text().strip()
            assert page.locator(".poem-box .poem").nth(1).inner_text().strip()
        print(f"BWV {w['id']}: ficha e {len(study['movements'])} movimentos navegáveis", flush=True)
    assert {64:8,121:6,133:6,151:5} == {w["id"]:len(w["study"]["movements"]) for w in studies if w["id"] in [64,121,133,151]}
    print(f"Acervo: {len(studies)}/{len(catalog)} registros com fichas preliminares; integridade estrutural aprovada.", flush=True)
    screenshots = ROOT / "test-screenshots"
    screenshots.mkdir(exist_ok=True)
    # Dois áudios MIDI preparados, independentes do player do YouTube.
    for bwv in (1, 4):
        page.goto(BASE + f"#listen/{bwv}", wait_until="domcontentloaded")
        room = page.locator("#listenBody")
        study = room.locator("[data-study-audio]")
        expect(study).to_contain_text("Versão sintetizada")
        expect(study).to_contain_text("Michel Rondeau")
        expect(study.get_by_role("link", name="CC BY-SA 4.0")).to_have_attribute(
            "href", "https://creativecommons.org/licenses/by-sa/4.0/"
        )
        expect(study.get_by_role("link", name="Ouvir no Wikimedia Commons", exact=False)).to_be_visible()
        expect(room.locator("a[href^='https://www.youtube.com/watch?v=']").first).to_be_visible()
        study.get_by_role("button", name="Tocar versão MIDI", exact=False).click()
        expect(study.locator("audio")).to_be_visible()
        page.wait_for_function("""bwv => {
            const audio = document.querySelector('#listenBody [data-study-audio] audio');
            return audio.currentSrc.endsWith('/media/bwv' + bwv + '-estudo.ogg')
                && Number.isFinite(audio.duration) && audio.currentTime > .3 && !audio.paused;
        }""", arg=bwv)
        page.screenshot(path=screenshots / f"audio-estudo-bwv-{bwv}.png", animations="disabled")
        room.locator("[data-video-choice]").first.click()
        assert study.locator("audio").evaluate("(audio) => audio.paused")
        expect(room.locator("iframe[data-bach-video]")).to_be_visible()
        page.goto(BASE + f"#bwv/{bwv}", wait_until="domcontentloaded")
        expect(page.locator("#detailBody [data-study-audio]")).to_be_visible()
        print(f"BWV {bwv}: versão MIDI reproduzida por HTTP; concerto e crédito preservados.", flush=True)
    page.route("**/media/bwv4-estudo.ogg", lambda route: route.abort())
    page.goto(BASE + "#listen/4", wait_until="domcontentloaded")
    study = page.locator("#listenBody [data-study-audio]")
    study.get_by_role("button", name="Tocar versão MIDI", exact=False).click()
    expect(study.get_by_role("status")).to_contain_text("O áudio de estudo está indisponível")
    expect(study.get_by_role("link", name="Ouvir no Wikimedia Commons", exact=False)).to_be_visible()
    page.unroute("**/media/bwv4-estudo.ogg")
    study.get_by_role("button", name="Tocar versão MIDI", exact=False).click()
    page.wait_for_function("document.querySelector('#listenBody [data-study-audio] audio').currentTime > .3")
    # Layout: validar diferentes dimensões e rotas, sem ocultar overflow artificialmente.
    for width, height in [(320, 740), (390, 844), (768, 1024), (1024, 768), (1440, 900), (1920, 1080)]:
        page.set_viewport_size({"width": width, "height": height})
        for path, selector in [("home","#home"),("catalog","#catalog"),("bwv/140/text","#detail"),("calendar","#calendar"),("listen/140","#listen"),("intro","#intro")]:
            page.goto(BASE + "#" + path, wait_until="domcontentloaded")
            expect(page.locator(selector)).to_be_visible()
            expect(page.locator("header .brand")).to_be_visible()
            if width in (390, 1440) and path in ("home", "calendar", "listen/140", "bwv/140/text"):
                page.screenshot(path=str(screenshots / f"{width}-{path.replace(chr(47), chr(45))}.png"), animations="disabled")
            page.wait_for_function("document.documentElement.scrollWidth <= innerWidth + 2")
        page.goto(BASE + "#calendar", wait_until="domcontentloaded")
        columns = page.locator("#calendar .liturgical-layout").evaluate("(el) => getComputedStyle(el).gridTemplateColumns.split(' ').length")
        assert columns == (2 if width > 1050 else 1), (width, columns)
        page.goto(BASE + "#catalog", wait_until="domcontentloaded")
        columns = page.locator("#catalogWorks").evaluate("(el) => getComputedStyle(el).gridTemplateColumns.split(' ').length")
        if width >= 1100:
            assert columns >= 4, (width, columns)
        print(f"Layout {width}x{height}: seis rotas sem overflow; cabeçalho visível", flush=True)
    mobile = browser.new_page(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
    mobile.on("pageerror", lambda error: errors.append(str(error)))
    mobile.goto(BASE, wait_until="domcontentloaded")
    expect(mobile.locator("header .brand")).to_be_visible()
    expect(mobile.locator("#home")).to_be_visible()
    assert mobile.evaluate("document.documentElement.scrollWidth <= innerWidth + 2"), "Overflow horizontal na home mobile"
    mobile.goto(BASE + "#listen/140", wait_until="domcontentloaded")
    expect(mobile.get_by_role("button", name="Reproduzir movimento 1", exact=True).first).to_be_visible()
    mobile.get_by_role("button", name="Reproduzir movimento 1", exact=True).first.click()
    mobile.wait_for_function("document.querySelector('#nativeAudio').currentTime > 0.3")
    expect(mobile.locator("#closePlayer")).to_be_visible()
    assert mobile.evaluate("document.documentElement.scrollWidth <= innerWidth + 2")
    mobile.wait_for_function("parseFloat(getComputedStyle(document.body).paddingBottom) >= document.querySelector('#player').offsetHeight - 1")
    mobile.locator("#closePlayer").click()
    mobile.goto(BASE + "#listen/1", wait_until="domcontentloaded")
    study = mobile.locator("#listenBody [data-study-audio]")
    study.get_by_role("button", name="Tocar versão MIDI", exact=False).click()
    expect(study.locator("audio")).to_be_visible()
    assert mobile.evaluate("document.documentElement.scrollWidth <= innerWidth + 2")
    mobile.screenshot(path=screenshots / "390-audio-estudo-bwv-1.png", animations="disabled")
    assert not errors, errors
    browser.close()
print("Homologação Chromium concluída: navegação, 7 áudios reais, player e estrutura do vídeo.")
