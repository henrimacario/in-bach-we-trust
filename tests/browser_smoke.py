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
    # O áudio real deve avançar mesmo ao trocar de abas de estudo.
    expect(page.locator("#playerStudy")).to_have_attribute("href", "#bwv/140/text/7")
    page.locator("#playerStudy").click()
    expect(page.locator("#detail")).to_be_visible()
    expect(page.locator("#tabContent")).to_have_attribute("data-study-tab", "text")
    expect(page.locator("#tabContent .anatomy button").nth(6)).to_have_attribute("aria-pressed", "true")
    page.get_by_role("tab", name="Movimentos", exact=True).click()
    expect(page.locator("#tabContent .anatomy button").nth(6)).to_have_attribute("aria-pressed", "true")
    page.locator("#tabContent .anatomy button").nth(2).click()
    assert page.evaluate("location.hash") == "#bwv/140/movements/3"
    page.get_by_role("tab", name="Texto & tradução", exact=True).click()
    assert page.evaluate("location.hash") == "#bwv/140/text/3"
    expect(page.locator("#tabContent .anatomy button").nth(2)).to_have_attribute("aria-pressed", "true")
    assert audio.evaluate("(a) => !a.paused && a.currentSrc.endsWith('/media/bwv140-7.ogg')")
    page.locator("#playerStudy").click()
    expect(page.locator("#tabContent .anatomy button").nth(6)).to_have_attribute("aria-pressed", "true")
    audio_before = audio.evaluate("(a) => a.currentTime")
    for name in ["Estudo", "Movimentos", "Texto & tradução", "Fontes & partituras", "Gravações"]:
        page.get_by_role("tab", name=name, exact=True).click()
        expect(page.locator("#tabContent")).to_be_visible()
        assert audio.evaluate("(a) => !a.paused"), name
    page.wait_for_function("t => document.querySelector('#nativeAudio').currentTime > t", arg=audio_before)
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
    expect(page.locator("#persistentVideo [role=status]")).to_contain_text("Não foi possível verificar")
    expect(page.get_by_role("button", name="Ouvir áudio aberto", exact=True)).to_be_visible()
    expect(page.locator("iframe[data-bach-video]")).to_have_attribute("referrerpolicy", "strict-origin-when-cross-origin")
    # Provedor bloqueado de propósito: comprovar identidade do iframe, não reprodução remota.
    page.evaluate("window.__testVideoFrame = document.querySelector('iframe[data-bach-video]')")
    page.locator("#videoStudy").click()
    expect(page.locator("#detail")).to_be_visible()
    for name in ["Visão geral", "Estudo", "Movimentos", "Texto & tradução", "Gravações", "Fontes & partituras"]:
        page.get_by_role("tab", name=name, exact=True).click()
        expect(page.locator("#videoDock")).to_be_visible()
        assert page.evaluate("window.__testVideoFrame === document.querySelector('iframe[data-bach-video]')"), name
    page.locator("#videoText").click()
    expect(page.locator("#tabContent")).to_have_attribute("data-study-tab", "text")
    page.get_by_label("Idioma da tradução").select_option("en")
    assert page.evaluate("window.__testVideoFrame === document.querySelector('iframe[data-bach-video]')")
    for width in [320, 390, 1440]:
        page.set_viewport_size({"width": width, "height": 844})
        page.wait_for_function("document.documentElement.scrollWidth <= innerWidth + 2")
        expect(page.locator("#closeVideo")).to_be_visible()
        assert page.evaluate("window.__testVideoFrame === document.querySelector('iframe[data-bach-video]')")
    page.locator("#videoRoom").click()
    expect(page.locator("#listen")).to_be_visible()
    assert page.evaluate("window.__testVideoFrame === document.querySelector('iframe[data-bach-video]')")
    page.locator("header nav a[href='#home']").click()
    expect(page.locator("#videoDock")).to_be_visible()
    page.locator("#closeVideo").click()
    expect(page.locator("iframe[data-bach-video]")).to_have_count(0)
    expect(page.locator("#videoDock")).to_be_hidden()
    print("Escuta contínua: áudio real através das abas; iframe persistente, navegação e fechamento verificados com provedor bloqueado.",flush=True)
    # Alternativas ficam visíveis antes de iniciar o iframe, sem abrir serviços pagos.
    page.goto(BASE + "#listen/140", wait_until="domcontentloaded")
    alternatives = page.locator('#listenBody [data-free-listening-alternatives="140"]')
    expect(alternatives).to_be_visible()
    expect(alternatives.locator('[data-direct-video]').first).to_have_attribute("target","_blank")
    expect(alternatives.locator('[data-institutional-source][href*="bachvereniging.nl"]').first).to_be_visible()
    expect(alternatives.locator('[data-institutional-source][href*="bachipedia.org"]').first).to_be_visible()
    assert alternatives.locator('a[href*="spotify"], a[href*="apple.com"]').count() == 0
    expect(page.locator('iframe[data-bach-video]')).to_have_count(0)
    page.goto(BASE + "#bwv/140/recordings", wait_until="domcontentloaded")
    expect(page.locator('#tabContent [data-free-listening-alternatives="140"]')).to_be_visible()
    page.goto(BASE + "#listen/143", wait_until="domcontentloaded")
    assert page.evaluate("freeListeningAlternatives(143).includes('data-direct-video')") is False
    assert page.evaluate("videoDiagnostic()") == ""
    print("Alternativas gratuitas visíveis antes da falha, links externos e estudo preservados; playback externo não certificado.",flush=True)
    # Programas de rádio oficiais: duas obras no mesmo programa, links externos.
    for bwv, program in [(61,123),(36,123),(33,110),(192,110),(62,72),(110,72)]:
        page.goto(BASE + f"#listen/{bwv}", wait_until="domcontentloaded")
        link = page.locator(f'#listenBody [data-free-listening-alternatives="{bwv}"] a[href*="beethovenfm.cl"][href$="programa-{program}/"]')
        expect(link).to_be_visible()
        expect(link).to_have_attribute("target", "_blank")
        expect(page.locator('iframe[data-bach-video]')).to_have_count(0)
    print("Seis obras com novas referências de rádio: navegação validada; áudio externo não certificado.", flush=True)
    # Simular os erros documentados pela API, sem gerar reproduções externas.
    page.evaluate("""() => {
        window.YT = {PlayerState:{PLAYING:1}, Player:class {
            constructor(iframe, opts){window.__videoEvents=opts.events;this.iframe=iframe}
            destroy(){}
        }};
    }""")
    page.goto(BASE + "#listen/140", wait_until="domcontentloaded")
    page.get_by_role("button", name="Concerto oficial", exact=False).first.click()
    page.wait_for_function("typeof window.__videoEvents?.onError === 'function'")
    for code, fragment in [(100,"removido"),(101,"restrição"),(150,"restrição"),(153,"identificação"),(5,"HTML5")]:
        page.evaluate("code => window.__videoEvents.onError({data:code})",code)
        expect(page.locator("#persistentVideo [role=status]")).to_contain_text(fragment)
        expect(page.locator("#videoHelp")).to_be_visible()
        expect(page.locator("#persistentVideo a").filter(has_text="Abra a fonte original")).to_be_visible()
    expect(page.locator('#videoHelp [data-institutional-source][href*="bachvereniging.nl"]').first).to_be_visible()
    expect(page.locator('#videoHelp [data-institutional-source][href*="bachipedia.org"]').first).to_have_attribute("target", "_blank")
    assert page.evaluate("institutionalVideoSources(140).every(r=>!r.url.includes('spotify')&&!r.url.includes('apple.com'))")
    page.locator("#videoHelp button").filter(has_text="Copiar diagnóstico").click()
    expect(page.locator("#videoDiagnosticText")).to_be_visible()
    diagnostic_text = page.locator("#videoDiagnosticText").input_value()
    assert "BWV 140" in diagnostic_text and "Código: 5" in diagnostic_text and "youtube.com/watch" in diagnostic_text
    page.evaluate("window.__videoEvents.onAutoplayBlocked()")
    expect(page.locator("#persistentVideo [role=status]")).to_contain_text("início automático")
    page.evaluate("window.__videoEvents.onStateChange({data:1})")
    expect(page.locator("#videoHelp")).to_be_hidden()
    page.evaluate("window.__videoEvents.onError({data:150})")
    page.locator("#videoHelp button").filter(has_text="Tentar novamente").click()
    expect(page.locator("#videoDock")).to_be_visible()
    expect(page.locator("#videoHelp")).to_be_hidden()
    page.locator("#closeVideo").click()
    print("Erros 100/101/150/153/5, autoplay, recuperação e tentativa explícita: simulados; reprodução remota não certificada.",flush=True)
    # Áudio aberto adicional: arquivo real, escopo explicitamente parcial.
    page.goto(BASE + "#listen/147", wait_until="domcontentloaded")
    page.locator("#listenBody [data-open-excerpt='147']").click()
    expect(page.locator("#videoDock")).to_be_visible()
    page.wait_for_function("""() => {
        const a=document.querySelector('#openExcerptAudio');
        return a && a.currentSrc.endsWith('/media/bwv147-10.ogg') && a.currentTime > .3 && !a.paused && !a.error;
    }""", timeout=30000)
    expect(page.locator("#videoText")).to_have_attribute("href", "#bwv/147/text/10")
    page.locator("#videoText").click()
    expect(page.locator("#tabContent")).to_have_attribute("data-study-tab","text")
    expect(page.locator("#tabContent .anatomy button").nth(9)).to_have_attribute("aria-pressed", "true")
    expect(page.locator("#tabContent [data-open-excerpt='147']")).to_be_visible()
    page.get_by_role("tab",name="Movimentos",exact=True).click()
    expect(page.locator("#tabContent .anatomy button").nth(9)).to_have_attribute("aria-pressed", "true")
    expect(page.locator("#tabContent [data-open-excerpt='147']")).to_be_visible()
    page.get_by_role("tab",name="Estudo",exact=True).click()
    assert page.locator("#openExcerptAudio").evaluate("(a)=>!a.paused")
    page.locator("#closeVideo").click()
    expect(page.locator("#openExcerptAudio")).to_have_count(0)
    print("BWV 147/10: áudio aberto local avançou e permaneceu durante o estudo.",flush=True)
    # Lote 120: a análise e a tradução oferecem a modalidade de escuta correta.
    for bwv, movement, has_specific in [(140, 3, True), (147, 10, True), (179, 4, True), (179, 5, False), (143, 2, False), (186, 3, False), (1, 2, False)]:
        page.goto(BASE + f"#bwv/{bwv}/movements/{movement}", wait_until="domcontentloaded")
        panel = page.locator("#tabContent")
        expect(panel.locator(".anatomy button").nth(movement - 1)).to_have_attribute("aria-pressed", "true")
        if bwv == 140:
            expect(panel.locator(f"[data-movement-audio='{movement}']")).to_be_visible()
            expect(panel.locator("[data-whole-work-source]")).to_have_count(0)
        else:
            expect(panel.locator(f"[data-whole-work-source='{bwv}']")).to_have_attribute("href", f"#listen/{bwv}")
            expect(panel).to_contain_text("A gravação integral não possui marcação confirmada para este movimento.")
        specific = panel.locator("[data-movement-audio], [data-open-excerpt], [data-movement-source]")
        expect(specific).to_have_count(1 if has_specific else 0)
        panel.get_by_role("button", name="Ver texto e tradução", exact=False).click()
        expect(panel).to_have_attribute("data-study-tab", "text")
        expect(panel.locator(".anatomy button").nth(movement - 1)).to_have_attribute("aria-pressed", "true")
        expect(specific).to_have_count(1 if has_specific else 0)
        panel.get_by_role("button", name="Ver análise musical", exact=False).click()
        expect(panel).to_have_attribute("data-study-tab", "movements")
        assert page.evaluate("location.hash") == f"#bwv/{bwv}/movements/{movement}"
    # Lote 125: concordâncias corais documentadas, sem modificar o player.
    groups = [
        [(9,1),(9,7),(86,6),(155,5),(186,6),(186,11),(117,1),(117,4),(117,9)],
        [(12,7),(75,7),(75,8),(75,14),(98,1),(99,1),(99,6),(100,1),(100,6),(144,3)],
        [(36,2),(36,6),(36,8),(61,1),(62,1),(62,6)],
        [(12,6),(64,8),(81,7),(87,7)],
        [(1,1),(1,6),(36,4),(37,3),(49,6),(61,6),(172,6)],
        [(140,1),(140,4),(140,7)],
        [(55,5),(146,8),(147,6),(147,10),(154,3)],
        [(4,1),(4,2),(4,3),(4,4),(4,5),(4,6),(4,7),(4,8),(158,4)],
        [(80,1),(80,2),(80,5),(80,8)],
        [(64,2),(91,1),(91,2),(91,6)],
        [(7,1),(7,7),(176,6)],
    ]
    assert page.evaluate("CHORALE_COMPARISONS.every(g=>g.members.every(([b,m])=>!!W.find(w=>w.id===b)?.study?.movements?.[m-1]))")
    for group in groups:
        for bwv, movement in group:
            page.goto(BASE + f"#bwv/{bwv}/movements/{movement}", wait_until="domcontentloaded")
            comparison = page.locator("#tabContent [data-chorale-comparison]")
            expect(comparison).to_be_visible()
            expect(comparison.locator("[data-related-movement]")).to_have_count(len(group)-1)
            expect(comparison.locator(f"[data-related-movement='{bwv}/{movement}']")).to_have_count(0)
            target_bwv, target_movement = next(x for x in group if x != (bwv,movement))
            expect(comparison.locator(f"[data-related-movement='{target_bwv}/{target_movement}']")).to_have_attribute("href", f"#bwv/{target_bwv}/movements/{target_movement}")
    page.goto(BASE + "#bwv/186/text/6", wait_until="domcontentloaded")
    comparison = page.locator("#tabContent [data-chorale-comparison]")
    expect(comparison).to_be_visible()
    comparison.locator("[data-related-movement='9/7']").click()
    expect(page.locator("#tabContent .anatomy button").nth(6)).to_have_attribute("aria-pressed", "true")
    assert page.evaluate("location.hash") == "#bwv/9/movements/7"
    page.goto(BASE + "#bwv/186/movements/3", wait_until="domcontentloaded")
    expect(page.locator("#tabContent [data-chorale-comparison]")).to_have_count(0)
    print("Escuta comparada: 64 movimentos, 11 melodias e links recíprocos verificados.",flush=True)
    # Lote 128: índice recolhível e pesquisa independente do catálogo principal.
    page.goto(BASE + "#catalog", wait_until="domcontentloaded")
    index = page.locator("#choraleIndex")
    expect(index.locator("summary")).to_be_visible()
    index.locator("summary").click()
    expect(index.locator("[data-chorale-index-group]")).to_have_count(11)
    expect(index.locator("[data-index-movement]")).to_have_count(64)
    query = index.get_by_role("searchbox", name="Pesquisar melodias corais")
    query.fill("Morgenstern")
    expect(index.locator("[data-chorale-index-group]")).to_have_count(1)
    expect(index.locator("[data-index-movement]")).to_have_count(7)
    query.fill("BWV 147/10")
    expect(index.locator("[data-chorale-index-group]")).to_have_count(1)
    expect(index.locator("[data-index-movement='147/10']")).to_be_visible()
    query.fill("zzzzsemresultadoszzzz")
    expect(index).to_contain_text("Nenhuma melodia encontrada")
    query.fill("BWV 140")
    expect(index.locator("[data-index-movement]")).to_have_count(3)
    index.locator("[data-index-movement='140/4']").click()
    expect(page.locator("#tabContent .anatomy button").nth(3)).to_have_attribute("aria-pressed", "true")
    assert page.evaluate("location.hash") == "#bwv/140/movements/4"
    page.goto(BASE + "#catalog", wait_until="domcontentloaded")
    query.fill("")
    index.locator("summary").click()
    expect(query).to_be_hidden()
    # Links diretos inválidos devem recuar ao primeiro movimento, sem travar.
    for suffix in ["0", "999", "abc", "2.5"]:
        page.goto(BASE + "#bwv/147/text/" + suffix, wait_until="domcontentloaded")
        expect(page.locator("#tabContent .anatomy button").first).to_have_attribute("aria-pressed", "true")
        expect(page.locator("#tabContent [data-open-excerpt='147']")).to_have_count(0)
    page.goto(BASE + "#bwv/147/movements/10", wait_until="domcontentloaded")
    expect(page.locator("#tabContent .anatomy button").nth(9)).to_have_attribute("aria-pressed", "true")
    expect(page.locator("#tabContent [data-open-excerpt='147']")).to_be_visible()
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
    assert len(studies) >= 26, "Regressão no acervo editorial"
    coverage_response = page.request.get(BASE + "acervo-status.json")
    assert coverage_response.ok
    coverage = coverage_response.json()
    assert coverage["catalogued"] == len(catalog)
    assert coverage["studies_preliminary"] == len(studies)
    assert coverage["movements"] == sum(len(work["study"]["movements"]) for work in studies)
    assert {work["id"] for work in coverage["pending"]} == {
        work["id"] for work in catalog if not work.get("study")
    }
    batch_ids = set(coverage["batch_ids"])
    assert batch_ids <= {work["id"] for work in studies if work["status"] == "draft"}
    for w in studies:
        study = w["study"]
        assert all(study.get(key) for key in ["subtitle", "facts", "overview_title", "overview", "highlight", "sections", "movements", "recordings", "sources"]), w["id"]
        for m in study["movements"]:
            assert all(isinstance(m.get(key), str) and m[key].strip() for key in ["title", "form", "voices", "analysis", "listen", "de", "pt", "en"]), (w["id"], m.get("title"))
        page.goto(BASE + f"#bwv/{w['id']}", wait_until="domcontentloaded")
        expect(page.locator("#detail")).to_be_visible()
        page.get_by_role("tab", name="Texto & tradução", exact=True).click()
        expect(page.locator(".anatomy button")).to_have_count(len(study["movements"]))
        poems = page.locator(".poem-box .poem")
        for n, movement in enumerate(study["movements"]):
            page.locator(".anatomy button").nth(n).click()
            if w["id"] in batch_ids:
                expect(poems.first).to_have_text(movement["de"])
                expect(poems.nth(1)).to_have_text(movement["pt"])
            else:
                assert poems.first.inner_text().strip()
                assert poems.nth(1).inner_text().strip()
        if w["id"] in batch_ids:
            language = page.get_by_label("Idioma da tradução")
            language.select_option("en")
            expect(poems.nth(1)).to_have_text(study["movements"][-1]["en"])
            language.select_option("pt")
        print(f"BWV {w['id']}: ficha e {len(study['movements'])} movimentos navegáveis", flush=True)
    assert {16:6,41:6,64:8,121:6,133:6,151:5,171:6} == {w["id"]:len(w["study"]["movements"]) for w in studies if w["id"] in [16,41,64,121,133,151,171]}
    print(f"Acervo: {len(studies)}/{len(catalog)} registros com fichas preliminares; integridade estrutural aprovada.", flush=True)
    # Novo ano litúrgico: três novos estudos e respectivas fontes.
    page.goto(BASE + "#calendar", wait_until="domcontentloaded")
    page.locator("#seasonButtons button").filter(has_text="Natal").first.click()
    page.locator("#calendarPanel .occasion").filter(has_text="Ano-Novo").first.click()
    for bwv in [16, 41, 171]:
        expect(page.locator(f"#calendarPanel a[href^='#bwv/{bwv}']").first).to_be_visible()
        page.goto(BASE + f"#bwv/{bwv}", wait_until="domcontentloaded")
        page.get_by_role("tab", name="Fontes & partituras", exact=True).click()
        expect(page.locator("#tabContent a[href*='ualberta.ca']").first).to_be_visible()
        page.goto(BASE + "#calendar", wait_until="domcontentloaded")
        page.locator("#seasonButtons button").filter(has_text="Natal").first.click()
        page.locator("#calendarPanel .occasion").filter(has_text="Ano-Novo").first.click()
    print("Ano-Novo: BWV 16, 41 e 171 com fichas, fontes e calendário integrados.", flush=True)
    # Obras de transmissão especial: avisos documentais e ausência de atribuição categórica.
    for bwv, note in [(143, "discutidas"), (190, "parcialmente")]:
        page.goto(BASE + f"#bwv/{bwv}", wait_until="domcontentloaded")
        expect(page.locator("#detailBody > .note").first).to_contain_text(note)
        page.get_by_role("tab", name="Texto & tradução", exact=True).click()
        expect(page.locator(".anatomy button")).to_have_count(7)
    page.goto(BASE + "#calendar", wait_until="domcontentloaded")
    page.locator("#seasonButtons button").filter(has_text="Natal").first.click()
    page.locator("#calendarPanel .occasion").filter(has_text="Ano-Novo").first.click()
    expect(page.locator("#calendarPanel a[href^='#bwv/190']").first).to_be_visible()
    expect(page.locator("#calendarPanel a[href^='#bwv/143']")).to_have_count(0)
    print("BWV 143/190: avisos de autenticidade e transmissão, sete movimentos e calendário verificados.", flush=True)
    # Epifania: validar fichas, número de movimentos, vídeos vinculados e ocasião.
    page.goto(BASE + "#calendar", wait_until="domcontentloaded")
    page.locator("#seasonButtons button").filter(has_text="Epifania").first.click()
    page.locator("#calendarPanel .occasion").filter(has_text="Epifania").first.click()
    for bwv in [65, 123]:
        expect(page.locator(f"#calendarPanel a[href^='#bwv/{bwv}']").first).to_be_visible()
    for bwv, count, video in [(65, 7, "qhzr7EU6XS8"), (123, 6, "fmFu5B_L_Mc")]:
        page.goto(BASE + f"#bwv/{bwv}", wait_until="domcontentloaded")
        page.get_by_role("tab", name="Texto & tradução", exact=True).click()
        expect(page.locator(".anatomy button")).to_have_count(count)
        page.get_by_role("tab", name="Fontes & partituras", exact=True).click()
        expect(page.locator("#tabContent a[href*='ualberta.ca']").first).to_be_visible()
        page.goto(BASE + f"#listen/{bwv}", wait_until="domcontentloaded")
        expect(page.locator(f"#listenBody a[href*='{video}']").first).to_be_visible()
    print("Epifania: BWV 65 e 123, 13 movimentos, fontes e gravações vinculadas verificados.", flush=True)
    # Primeiro domingo após a Epifania: três cantatas, 20 movimentos.
    page.goto(BASE + "#calendar", wait_until="domcontentloaded")
    page.locator("#seasonButtons button").filter(has_text="Epifania").first.click()
    page.locator("#calendarPanel .occasion").filter(has_text="1º domingo após a Epifania").first.click()
    for bwv in [32, 124, 154]:
        expect(page.locator(f"#calendarPanel a[href^='#bwv/{bwv}']").first).to_be_visible()
    for bwv, count, host in [(32, 6, "bachvereniging.nl"), (124, 6, "bachipedia.org"), (154, 8, "bachipedia.org")]:
        page.goto(BASE + f"#bwv/{bwv}", wait_until="domcontentloaded")
        page.get_by_role("tab", name="Texto & tradução", exact=True).click()
        expect(page.locator(".anatomy button")).to_have_count(count)
        page.get_by_role("tab", name="Fontes & partituras", exact=True).click()
        expect(page.locator("#tabContent a[href*='ualberta.ca']").first).to_be_visible()
        page.get_by_role("tab", name="Gravações", exact=True).click()
        expect(page.locator(f"#tabContent a[href*='{host}']").first).to_be_visible()
    print("Primeiro domingo após Epifania: BWV 32, 124, 154, 20 movimentos e fontes verificadas.", flush=True)
    # Segundo domingo após a Epifania.
    page.goto(BASE + "#calendar", wait_until="domcontentloaded")
    page.locator("#seasonButtons button").filter(has_text="Epifania").first.click()
    page.locator("#calendarPanel .occasion").filter(has_text="2º domingo após a Epifania").first.click()
    for bwv in [3, 13, 155]:
        expect(page.locator(f"#calendarPanel a[href^='#bwv/{bwv}']").first).to_be_visible()
    for bwv, count, host in [(3, 6, "bachipedia.org"), (13, 6, "bachipedia.org"), (155, 5, "bachvereniging.nl")]:
        page.goto(BASE + f"#bwv/{bwv}", wait_until="domcontentloaded")
        page.get_by_role("tab", name="Texto & tradução", exact=True).click()
        expect(page.locator(".anatomy button")).to_have_count(count)
        page.get_by_role("tab", name="Fontes & partituras", exact=True).click()
        expect(page.locator("#tabContent a[href*='ualberta.ca']").first).to_be_visible()
        page.get_by_role("tab", name="Gravações", exact=True).click()
        expect(page.locator(f"#tabContent a[href*='{host}']").first).to_be_visible()
    print("Segundo domingo após Epifania: BWV 3, 13 e 155, 17 movimentos e fontes verificadas.", flush=True)
    # Destaque semanal: calendário, virada de domingo, obras relacionadas e rotas.
    page.goto(BASE + "#home", wait_until="domcontentloaded")
    expect(page.locator("#weeklyFeature")).to_be_visible()
    for date, expected_id, mode in [
        ([2026, 11, 8], 70, "related"),
        ([2026, 11, 12], 70, "related"),
        ([2026, 11, 13], 186, "related"),
        ([2026, 11, 20], 132, "liturgical"),
        ([2027, 0, 6], None, None),
    ]:
        selection = page.evaluate("""parts => {
            const date = new Date(parts[0],parts[1],parts[2],12);
            renderWeekly(date);
            const selected = weeklySelection(date);
            return {id:selected.work.id,mode:selected.mode,hasStudy:!!selected.work.study,occasion:selected.event?.title};
        }""", date)
        assert selection["hasStudy"], selection
        if expected_id is not None:
            assert selection["id"] == expected_id and selection["mode"] == mode, selection
        expect(page.locator("#weeklyContent [data-weekly-bwv]")).to_have_count(1)
        expect(page.locator("#weeklyContent a").first).to_have_attribute("href", f"#bwv/{selection['id']}")
        if mode == "related":
            expect(page.locator("#weeklyContent .weekly-extra")).to_contain_text("Weimar")
    page.evaluate("renderWeekly(new Date(2026,11,8,12))")
    page.locator("#weeklyContent a[href='#bwv/70']").first.click()
    expect(page.locator("#detail")).to_be_visible()
    expect(page.locator("#detailBody h1")).to_be_visible()
    page.goto(BASE + "#home", wait_until="domcontentloaded")
    expect(page.locator("#weeklyContent [data-weekly-bwv]")).to_be_visible()
    for width in (320,390,1440):
        page.set_viewport_size({"width":width,"height":900})
        page.wait_for_function("document.documentElement.scrollWidth <= innerWidth + 2")
        expect(page.locator("#weeklyContent .weekly-card")).to_be_visible()
    print("Cantata da Semana: seleção determinística, mudança semanal, notas históricas, links e layout aprovados.",flush=True)
    # Estudos complementares: não colidem com IDs numéricos e não alteram o catálogo principal.
    page.goto(BASE + "#catalog", wait_until="domcontentloaded")
    page.locator("#catalogSearch").fill("69a")
    expect(page.locator("#supplementaryCatalog a[href='#bwv/69a']")).to_be_visible()
    expect(page.locator("#supplementaryCatalog a[href='#bwv/11']")).to_have_count(0)
    expect(page.locator("#catalogWorks")).not_to_contain_text("Nenhuma cantata encontrada")
    page.locator("#supplementaryCatalog a[href='#bwv/69a']").click()
    expect(page.locator("#detailBody h1")).to_contain_text("Lobe den Herrn")
    expect(page.locator("[data-supplementary-movement]")).to_have_count(6)
    expect(page.locator("[data-supplementary-movement='1']")).to_contain_text("Louva ao Senhor")
    expect(page.locator("#detailBody a[href='#bwv/69']")).to_be_visible()
    page.locator("#detailBody a[href='#bwv/69']").click()
    expect(page.locator("#detailBody a[href='#bwv/69a']")).to_be_visible()
    page.goto(BASE + "#bwv/11", wait_until="domcontentloaded")
    expect(page.locator("[data-supplementary-movement]")).to_have_count(11)
    expect(page.locator("#detailBody h1")).to_contain_text("Lobet Gott")
    assert page.evaluate("W.length") == 207
    assert page.evaluate("SUPPLEMENTARY_WORKS.every(w=>w.movement_studies.every(m=>m.en&&m.pt&&m.de))")
    for width in (320, 390, 1440):
        page.set_viewport_size({"width":width,"height":900})
        page.wait_for_function("document.documentElement.scrollWidth <= innerWidth + 2")
    page.goto(BASE + "#catalog", wait_until="domcontentloaded")
    expect(page.locator("#catalogSearch")).to_be_visible()
    page.locator("#catalogSearch").fill("")
    expect(page.locator("#supplementaryCatalog a[href='#bwv/11']")).to_be_visible()
    expect(page.locator("#supplementaryCatalog a[href='#bwv/69a']")).to_be_visible()
    print("BWV 11 e 69a: 17 movimentos complementares, busca, rotas e layout verificados.",flush=True)
    # Concertos novos: verificação da ligação entre ficha, sala e fonte oficial.
    for bwv, video in [[71,"6LdC03ikkNI"],[191,"Zkx1vgl7RbU"],[194,"rN_6VqK-6hc"],[196,"YNjAHgMMsFs"],[197,"zk7TpLLIa5A"],[198,"DTPRzSV-zZg"],[203,"wWTbcp2ApCY"],[204,"ib6S_95S2q4"],[207,"xVGlNAkyZkc"],[208,"DKPUl1GdtTo"],[210,"Lg2Sv_D6-Q4"],[212,"KGMZaPYm-T4"],[213,"KEDllNTTQac"]]:
        page.goto(BASE + f"#listen/{bwv}", wait_until="domcontentloaded")
        expect(page.locator(f"#listenBody a[href*='{video}']").first).to_be_visible()
        expect(page.locator("#listenBody [data-video-choice]").first).to_be_visible()
        expect(page.locator("#listenBody iframe")).to_have_count(0)
        page.goto(BASE + f"#bwv/{bwv}/recordings", wait_until="domcontentloaded")
        expect(page.locator("#tabContent [data-video-choice]").first).to_be_visible()
    print("13 novos concertos: ligação ficha/escuta/fonte original aprovada; reprodução externa não certificada.",flush=True)
    # Fontes parciais não contam como player integral.
    page.goto(BASE + "#listen/179", wait_until="domcontentloaded")
    expect(page.locator("#listenBody [data-partial-recordings='179']")).to_contain_text("Não é uma gravação integral")
    expect(page.locator("#listenBody [data-partial-recordings='179'] [data-movement-source]")).to_have_count(2)
    page.goto(BASE + "#bwv/179/text", wait_until="domcontentloaded")
    page.locator(".anatomy button").nth(3).click()
    expect(page.locator("#tabContent [data-movement-source='4']")).to_have_attribute("href","https://www.youtube.com/watch?v=b8agDP5rz2I")
    page.locator(".anatomy button").nth(5).click()
    expect(page.locator("#tabContent [data-movement-source='6']")).to_have_attribute("href","https://www.youtube.com/watch?v=-oSpezLiU6I")
    page.locator(".anatomy button").nth(0).click()
    expect(page.locator("#tabContent [data-movement-source]")).to_have_count(0)
    page.goto(BASE + "#listen/186", wait_until="domcontentloaded")
    expect(page.locator("#listenBody [data-shared-concert='186']")).to_contain_text("segunda obra")
    expect(page.locator("#listenBody [data-shared-concert='186'] a")).to_have_attribute("href","https://www.youtube.com/watch?v=sJBvr0p0An0&t=2170s")
    expect(page.locator("#listenBody [data-shared-concert='186'] a")).to_have_attribute("target","_blank")
    expect(page.locator("#listenBody [data-shared-concert='186']")).to_contain_text("36:10")
    for route, region in [("#listen/179", "#listenBody"), ("#bwv/179/recordings", "#tabContent")]:
        page.goto(BASE + route, wait_until="domcontentloaded")
        radio = page.locator(region + " [data-shared-concert='179'] a")
        expect(radio).to_be_visible()
        expect(radio).to_have_attribute("href","https://www.beethovenfm.cl/podcast/bach-santiago-la-cantata-del-domingo-programa-108/")
        expect(radio).to_have_attribute("target","_blank")
    page.goto(BASE + "#bwv/186/recordings", wait_until="domcontentloaded")
    expect(page.locator("#tabContent [data-shared-concert='186'] a")).to_have_attribute("href","https://www.youtube.com/watch?v=sJBvr0p0An0&t=2170s")
    for route, region in [("#listen/143", "#listenBody"), ("#bwv/143/recordings", "#tabContent")]:
        page.goto(BASE + route, wait_until="domcontentloaded")
        source = page.locator(region + " [data-shared-concert='143'] a")
        expect(source).to_be_visible()
        expect(source).to_have_attribute("href","https://www.youtube.com/watch?v=Qle1e05m-MA")
        expect(source).to_have_attribute("target","_blank")
        expect(page.locator(region + " [data-shared-concert='143']")).to_contain_text("14:06")
    # Lote 118: fontes de consulta separadas das gravações incorporadas.
    extra_expected = {
        143: {"educational": "https://bach-cantatas.com/Mus/BWV143-Mus.htm", "commercial": "https://www.challengerecords.com/products/1166022848136"},
        179: {"commercial": "https://www.eclassical.com/eclassical/conductors/suzuki-masaaki/js-bach-cantatas-vol10-bwv-179-105-186"},
        186: {"commercial": "https://www.eclassical.com/eclassical/conductors/suzuki-masaaki/js-bach-cantatas-vol10-bwv-179-105-186"},
    }
    for bwv, sources in extra_expected.items():
        for route, region in [(f"#listen/{bwv}", "#listenBody"), (f"#bwv/{bwv}/recordings", "#tabContent")]:
            page.goto(BASE + route, wait_until="domcontentloaded")
            group = page.locator(f"{region} [data-extra-recordings='{bwv}']")
            expect(group).to_be_visible()
            expect(group).to_contain_text("sem player incorporado")
            expect(group.locator("[data-reference-kind]")).to_have_count(len(sources))
            for kind, url in sources.items():
                card = group.locator(f"[data-reference-kind='{kind}']")
                expect(card).to_contain_text("acesso integral gratuito não confirmado" if kind == "commercial" else "Reprodução não conferida", ignore_case=True)
                link = card.locator("a")
                expect(link).to_have_attribute("href", url)
                expect(link).to_have_attribute("target", "_blank")
                expect(link).to_have_attribute("rel", "noopener noreferrer")
            expect(group.locator("audio, video, iframe")).to_have_count(0)
    page.goto(BASE + "#listen/140", wait_until="domcontentloaded")
    expect(page.locator("#listenBody [data-extra-recordings]")).to_have_count(0)
    assert page.evaluate("[143,179,186].every(id=>!canListen(id))")
    print("BWV 143/179/186: fontes externas verificadas em ambas as rotas, sem certificar reprodução.",flush=True)
    # Lote institucional: testar todos os vínculos selecionados sem disparar 115 players externos.
    manifest = json.loads((ROOT / "data/research/institutional-concerts-selection.json").read_text(encoding="utf-8"))
    assert manifest["works"] == 113 and len(manifest["selected"]) == 115
    assert page.evaluate("W.filter(w=>canListen(w.id)).length") == 204
    page.goto(BASE + "#listen/193", wait_until="domcontentloaded")
    expect(page.locator("#listenBody [data-video-choice]").first).to_contain_text("reconstrução não identificada")
    expect(page.locator("#listenBody [data-direct-video][href*='cb-cHBDAej4']")).to_be_visible()
    page.goto(BASE + "#bwv/193/recordings", wait_until="domcontentloaded")
    expect(page.locator("#tabContent")).to_contain_text("A edição ou reconstrução utilizada não foi identificada")
    print("BWV 193: vínculo de concerto do intérprete e ressalva de reconstrução verificados; playback não certificado.",flush=True)
    for entry in manifest["selected"]:
        bwv, video = entry["id"], entry["video"]
        page.goto(BASE + f"#listen/{bwv}", wait_until="domcontentloaded")
        expect(page.locator(f"#listenBody a[href*='{video}']").first).to_be_visible()
        expect(page.locator("#listenBody iframe")).to_have_count(0)
    print("115 concertos institucionais de 113 obras: links e sala de audição verificados; reprodução externa não certificada.",flush=True)
    # Lote 66: fontes institucionais e fragmento preservado BWV 200.
    for bwv, video in [[83,"Rkj2IWR8C3A"],[124,"t3RefsT_-Yo"],[200,"eN3ka3A5jPI"]]:
        page.goto(BASE + f"#listen/{bwv}", wait_until="domcontentloaded")
        expect(page.locator(f"#listenBody a[href*='{video}']").first).to_be_visible()
        expect(page.locator("#listenBody [data-video-choice]").first).to_be_visible()
        expect(page.locator("#listenBody iframe")).to_have_count(0)
        page.goto(BASE + f"#bwv/{bwv}/recordings", wait_until="domcontentloaded")
        expect(page.locator("#tabContent [data-video-choice]").first).to_be_visible()
    print("Lote 66: três novos vínculos verificados; playback externo não certificado.", flush=True)
    # Lote 68: quatro referências de concerto, sem autoplay externo.
    for bwv, video in [[43,"NDOLaMd3bPM"],[113,"aUpzGCXw5PQ"],[125,"kG_1fbzSZdQ"],[201,"ORxbBLry6dE"]]:
        page.goto(BASE + f"#listen/{bwv}", wait_until="domcontentloaded")
        expect(page.locator(f"#listenBody a[href*='{video}']").first).to_be_visible()
        expect(page.locator("#listenBody [data-video-choice]").first).to_be_visible()
        expect(page.locator("#listenBody iframe")).to_have_count(0)
        page.goto(BASE + f"#bwv/{bwv}/recordings", wait_until="domcontentloaded")
        expect(page.locator("#tabContent [data-video-choice]").first).to_be_visible()
    print("Lote 68: quatro vínculos de concerto verificados; playback externo não certificado.", flush=True)
    # Sala de audição: acervo inteiro, fontes externas e filtro de player.
    page.goto(BASE + "#listen/140", wait_until="domcontentloaded")
    queue = page.locator(".room-queue")
    assert queue.locator("[data-room-id]").count() == len(studies)
    external_id = page.evaluate("W.find(w=>hasRecordingReferences(w)&&!canListen(w.id)).id")
    search = queue.get_by_label("Pesquisar na sala de audição")
    search.fill(str(external_id))
    target = queue.locator(f"[data-room-id='{external_id}']")
    expect(target).to_be_visible()
    queue.locator("#roomOnlyEmbedded").check()
    expect(target).to_be_hidden()
    queue.locator("#roomOnlyEmbedded").uncheck()
    expect(target).to_be_visible()
    target.click()
    expect(page.locator("#listenBody h2").nth(1)).to_contain_text("Gravações de referência")
    expect(page.locator("#listenBody a").filter(has_text="Abrir fonte").first).to_be_visible()
    expect(page.locator("#listenBody iframe")).to_have_count(0)
    expect(page.locator(".room-queue")).to_be_visible()
    page.goto(BASE + f"#bwv/{external_id}", wait_until="domcontentloaded")
    expect(page.locator(f"#detailBody a[href='#listen/{external_id}']").first).to_be_visible()
    print("Sala de audição: referências externas, filtro de player e retorno ao estudo verificados.", flush=True)
    screenshots = ROOT / "test-screenshots"
    screenshots.mkdir(exist_ok=True)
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
    # Lote 135: edições independentes, idioma do documento e navegação do libreto.
    locale_page = browser.new_page(viewport={"width": 390, "height": 844})
    locale_page.on("pageerror", lambda error: errors.append(str(error)))
    for code, home, catalog, movement, missing in [
        ("en", "Home", "Cantata library", "Movement", "English working translation"),
        ("es", "Inicio", "Biblioteca de cantatas", "Movimiento", "Sion oye cantar a los vigías"),
        ("de", "Startseite", "Kantatenbibliothek", "Satz", None),
        ("ja", "ホーム", "カンタータ作品目録", "楽章", "シオンは見張り人の歌を聞き"),
    ]:
        locale_page.goto(BASE + "?lang=" + code + "#catalog", wait_until="domcontentloaded")
        expect(locale_page.locator("html")).to_have_attribute("lang", code)
        expect(locale_page.locator("#siteLocale")).to_have_value(code)
        expect(locale_page.locator("#localePreview")).to_be_visible()
        expect(locale_page.locator("#catalog")).to_be_hidden()
        expect(locale_page.locator(".navlinks a").first).to_have_text(home)
        expect(locale_page.locator("#localePreview h1")).to_have_text(catalog)
        # Full title coverage and localized search, preserving original headings.
        if code in ("en", "es", "ja"):
            expect(locale_page.locator("#localeResults article")).to_have_count(207)
            expect(locale_page.locator("#localeResults [data-translated-title]")).to_have_count(207)
            assert locale_page.evaluate("W.every(w => typeof LOCALE_BATCH_TITLES[w.id]?.[SITE_LOCALE] === 'string' && LOCALE_BATCH_TITLES[w.id][SITE_LOCALE].trim().length > 0)")
            phrase = {"en": "Treacherous love", "es": "Amor traidor", "ja": "裏切りの愛"}[code]
            locale_page.locator("#localeSearch").fill(phrase)
            expect(locale_page.locator("#localeResults article")).to_have_count(1)
            expect(locale_page.locator("#localeResults h3")).to_have_text("Amore traditore")
            expect(locale_page.locator("#localeResults h3")).to_have_attribute("lang", "it")
            expect(locale_page.locator("#localeResults [data-translated-title='203']")).to_have_text(phrase)
        locale_page.locator("#localeSearch").fill("BWV 140")
        expect(locale_page.locator("#localeResults article")).to_have_count(1)
        locale_page.locator("#localeResults a").click()
        expect(locale_page.locator("#localePreview .poem").first).to_contain_text("Wachet auf")
        locale_page.locator(".locale-movement a").nth(3).click()
        expect(locale_page.locator("#localePreview > h2")).to_contain_text(movement + " 4")
        expect(locale_page.locator(".locale-movement a").nth(3)).to_have_attribute("aria-current", "true")
        if missing:
            expect(locale_page.locator("#localePreview")).to_contain_text(missing)
        else:
            expect(locale_page.locator("#localePreview .poem-box")).to_have_count(1)
        expect(locale_page.locator("[data-locale-study='140']")).to_be_visible()
        expect(locale_page.locator(".locale-pilot h3")).to_have_count(6)
        expect(locale_page.locator(".locale-pilot li")).to_have_count(7)
        for n in range(1, 8):
            locale_page.locator(".locale-movement a").nth(n-1).click()
            expect(locale_page.locator(".locale-movement a").nth(n-1)).to_have_attribute("aria-current", "true")
            if code in ("es", "ja"):
                translation = locale_page.locator("#localePreview .poem").last.inner_text()
                assert len(translation) > 30, (code, n, translation)
                assert translation not in ("Esta traducción todavía no está preparada.", "この翻訳はまだ準備されていません。"), (code, n)
        if code in ("es", "ja"):
            locale_page.goto(BASE + "?lang=" + code + "#bwv/1/text/1", wait_until="domcontentloaded")
            expect(locale_page.locator("#localePreview .poem").last).to_have_text("Esta traducción todavía no está preparada." if code == "es" else "この翻訳はまだ準備されていません。")
            expect(locale_page.locator("[data-locale-study='140']")).to_have_count(0)
        locale_page.wait_for_function("document.documentElement.scrollWidth <= innerWidth + 2")
        locale_page.goto(BASE + "?lang=" + code + "#bwv/140/text/2.5", wait_until="domcontentloaded")
        expect(locale_page.locator(".locale-movement a").first).to_have_attribute("aria-current", "true")
    # Áudio real nas quatro edições internacionais; a mídia deve sobreviver à troca de rota.
    for code in ("en", "es", "de", "ja"):
        locale_page.goto(BASE + "?lang=" + code + "#listen/140", wait_until="domcontentloaded")
        expect(locale_page.locator("[data-locale-audio]")).to_have_count(7)
        locale_page.locator('[data-locale-audio="0"]').click()
        locale_page.wait_for_function("""() => {
            const a=document.querySelector('#localeNativeAudio');
            return a && a.currentSrc.endsWith('/media/bwv140-1.ogg') && !a.paused && a.currentTime > 0.3 && !a.error;
        }""", timeout=30000)
        locale_page.evaluate("window.__localeAudio = document.querySelector('#localeNativeAudio')")
        locale_page.locator('#localeVideoDock a[href^="#bwv/140/text/"]').click()
        expect(locale_page.locator("#localePreview .locale-movement")).to_be_visible()
        assert locale_page.evaluate("window.__localeAudio === document.querySelector('#localeNativeAudio') && !window.__localeAudio.paused")
        before=locale_page.evaluate("window.__localeAudio.currentTime")
        locale_page.wait_for_function("t => window.__localeAudio.currentTime > t", arg=before)
        locale_page.locator("#localeAudioNext").click()
        locale_page.wait_for_function("""() => {
            const a=document.querySelector('#localeNativeAudio');
            return a && a.currentSrc.endsWith('/media/bwv140-2.ogg') && !a.paused && a.currentTime > 0.3 && !a.error;
        }""", timeout=30000)
        locale_page.locator("#closeLocaleVideo").click()
        expect(locale_page.locator("#localeVideoDock")).to_be_hidden()
        print(f"Áudio internacional {code}: dois movimentos reais e continuidade durante estudo verificados.", flush=True)
    locale_page.goto(BASE + "?lang=ja#bwv/140/text/4", wait_until="domcontentloaded")
    locale_page.locator("#siteLocale").select_option("pt")
    expect(locale_page.locator("#detail")).to_be_visible()
    expect(locale_page.locator("html")).to_have_attribute("lang", "pt-BR")
    expect(locale_page.locator("#tabContent .anatomy button").nth(3)).to_have_attribute("aria-pressed", "true")
    locale_page.close()
    print("Idiomas: edições preliminares EN/ES/DE/JA, catálogo, libreto, ausência de tradução e retorno PT verificados.", flush=True)
    assert not errors, errors
    browser.close()
print("Homologação Chromium concluída: navegação, 7 áudios reais, player e estrutura do vídeo.")
