"""Homologação HTTP do build com Playwright. Use --offline para o build parcial."""
import argparse
import hashlib
import json
import os
import traceback
from pathlib import Path
from urllib.parse import urlsplit

from playwright.sync_api import expect, sync_playwright

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--url', default='http://127.0.0.1:3000/')
parser.add_argument('--offline', action='store_true')
parser.add_argument('--browser', choices=('chromium', 'firefox', 'webkit'), default='chromium')
parser.add_argument('--executable')
parser.add_argument('--probe-video', action='store_true', help='Registrar tentativa real de vídeo')
args = parser.parse_args()
artifacts = Path('test-results') / args.browser
artifacts.mkdir(parents=True, exist_ok=True)
html = Path('index.html').read_text(encoding='utf-8')
manifest, _ = json.JSONDecoder().raw_decode(html.split('const MEDIA_MANIFEST=', 1)[1])
origin = urlsplit(args.url).netloc
errors, requests, bad_responses, console_errors = [], [], [], []
played = []
video_probe = None
result = "incompleto"

with sync_playwright() as playwright:
    browser = getattr(playwright, args.browser).launch(executable_path=args.executable)
    page = browser.new_page(viewport={'width': 1280, 'height': 900}, reduced_motion='reduce')
    page.on('pageerror', lambda error: errors.append(str(error)))
    page.on('console', lambda msg: console_errors.append(msg.text) if msg.type == 'error' else None)
    page.on('requestfailed', lambda request: requests.append([request.url, request.failure]))
    page.on('response', lambda response: bad_responses.append([response.url, response.status])
            if response.status >= 400 and urlsplit(response.url).netloc == origin else None)
    page.set_default_timeout(12000)

    def go(route, section):
        page.goto(args.url + route)
        expect(page.locator(f'#{section}.active')).to_be_visible()
        expect(page.locator('header .brand')).to_be_visible()

    try:
        go('', 'home')
        expect(page.locator('header nav')).to_be_visible()
        page.screenshot(path=artifacts / 'home-desktop.png')
        page.locator('header a[href="#catalog"]').click()
        expect(page.locator('#catalog.active')).to_be_visible()
        page.locator('#catalogSearch').fill('BWV 140')
        expect(page.locator('#catalogWorks a[href="#bwv/140"]').first).to_be_visible()
        page.locator('#genre').select_option('Profana')
        expect(page.locator('#catalogWorks .empty')).to_be_visible()
        page.locator('#genre').select_option(index=0)
        page.locator('#catalogFilters button', has_text='Alegria').click()
        expect(page.locator('#catalogFilters button', has_text='Alegria')).to_have_attribute('aria-pressed', 'true')
        page.locator('#catalogSearch').fill('xyz sem resultado')
        expect(page.locator('#catalogWorks .empty')).to_be_visible()
        page.locator('#searchBtn').click()
        page.locator('#quickSearch').fill('BWV 140')
        page.locator('#quickSearch').press('Enter')
        expect(page.locator('#detail.active h1')).to_contain_text('Wachet auf')
        page.get_by_role('tab', name='Estudo', exact=True).click()
        expect(page.locator('#tabContent h2')).to_contain_text('Contexto')
        page.get_by_role('tab', name='Movimentos').click()
        page.locator('.anatomy button').nth(1).click()
        expect(page.locator('#tabContent .eyebrow').last).to_contain_text('MOVIMENTO 2')
        page.get_by_role('tab', name='Texto & tradução').click()
        page.get_by_label('Idioma da tradução').select_option('en')
        expect(page.locator('#tabContent')).to_contain_text('ENGLISH')
        page.get_by_role('tab', name='Fontes & partituras').click()
        expect(page.locator('#tabContent a').first).to_be_visible()
        expect(page.locator('.score-credit a')).to_have_attribute('href', manifest['bwv140.jpg']['source'])
        report = page.request.get(args.url + 'midias-status.json')
        assert report.ok
        records = {row['arquivo']: row for row in report.json()}
        assert records.keys() == manifest.keys()
        for key, item in manifest.items():
            if not records[key]['verificado']:
                assert args.offline or not key.endswith('.ogg'), key
                continue
            response = page.request.get(args.url + 'media/' + key)
            assert response.ok, key
            assert response.headers['content-type'].split(';')[0] == item['type'], key
            data = response.body()
            assert len(data) == item['bytes'] and hashlib.sha1(data).hexdigest() == item['sha1'], key
        if records['bwv140.jpg']['verificado']:
            expect(page.locator('.score-art')).to_be_visible()
            assert page.locator('.score-art').evaluate('(image) => image.naturalWidth > 0')
        go('#detail', 'detail')
        expect(page.locator('#detailBody')).to_contain_text('Obra não encontrada')
        go('#bwv/99999', 'detail')
        expect(page.locator('#detailBody')).to_contain_text('Obra não encontrada')
        go('#calendar', 'calendar')
        page.locator('#year').select_option('2025')
        page.locator('#seasonButtons button', has_text='Advento').click()
        page.locator('#calendarPanel .occasion').first.click()
        expect(page.locator('#calendarPanel a[href="#bwv/61"]')).to_be_visible()
        go('#intro', 'intro')
        go('#listen/99999', 'listen')
        expect(page.locator('#listenBody')).to_contain_text('Obra não encontrada')
        go('#listen/140', 'listen')
        page.get_by_label('Pesquisar na sala de audição').fill('xyz sem resultado')
        expect(page.locator('#roomEmpty')).to_be_visible()
        page.get_by_label('Pesquisar na sala de audição').clear()

        audio = page.locator('#nativeAudio')
        for index in range(7):
            if not records[f'bwv140-{index + 1}.ogg']['verificado']:
                continue
            page.locator(f'[data-track="{index}"] button').click()
            expect(page.locator('#nowTitle')).to_contain_text(f'BWV 140 · {index + 1}.')
            page.wait_for_function(
                """index => nativeAudio.currentSrc.endsWith('bwv140-' + (index + 1) + '.ogg')
                && Number.isFinite(nativeAudio.duration) && nativeAudio.currentTime > .3
                && !nativeAudio.paused""", arg=index)
            duration = audio.evaluate('(audio) => audio.duration')
            assert abs(duration - manifest[f'bwv140-{index + 1}.ogg']['duration']) < 1
            audio.evaluate('(audio) => audio.pause()')
            expect(page.locator('#playerStatus')).to_contain_text('pausado')
            paused_at = audio.evaluate('(audio) => audio.currentTime')
            page.locator(f'[data-track="{index}"] button').click()
            page.wait_for_function('previous => nativeAudio.currentTime > previous + .2', arg=paused_at)
            played.append(index + 1)
            print(f'Movimento {index + 1}: metadados, reprodução, pausa e retomada ({duration:.3f}s)', flush=True)
        assert played, 'Nenhuma faixa reproduzida'
        if played == list(range(1, 8)):
            page.locator('#prevTrack').click()
            expect(page.locator('#nowTitle')).to_contain_text('BWV 140 · 6.')
            page.locator('#nextTrack').click()
            page.wait_for_function("nativeAudio.currentSrc.endsWith('bwv140-7.ogg') && nativeAudio.readyState >= 2")
            page.wait_for_function('nativeAudio.seekable.length && nativeAudio.seekable.end(0) >= nativeAudio.duration - .5')
            audio.evaluate('(audio) => { audio.currentTime = audio.duration - .3; }')
            expect(page.locator('#playerStatus')).to_have_text('Cantata concluída.')
        page.locator('#closePlayer').click()
        expect(page.locator('#player')).to_be_hidden()

        page.route('https://upload.wikimedia.org/**', lambda route: route.abort())
        page.route('**/media/bwv140-1.ogg', lambda route: route.abort())
        page.locator('[data-track="0"] button').click()
        expect(page.locator('#playerStatus')).to_contain_text('Não foi possível reproduzir')
        expect(page.locator('#audioSource')).to_have_attribute('href', manifest['bwv140-1.ogg']['source'])
        expect(page.locator('#retryAudio')).to_be_visible()
        page.unroute('**/media/bwv140-1.ogg')
        page.locator('#retryAudio').click()
        page.wait_for_function('nativeAudio.currentTime > .2 && !nativeAudio.paused')
        page.locator('#closePlayer').click()

        if args.probe_video:
            page.locator('[data-video-choice]').first.click()
            status = page.locator('#roomVideo [role=status]')
            expect(status).not_to_have_text('Carregando vídeo…', timeout=20000)
            video_probe = {
                'estado': status.inner_text(),
                'embed': page.locator('#roomVideo iframe').get_attribute('src'),
                'fonte': page.locator('#roomVideo a').get_attribute('href'),
            }
            print('YouTube BWV 140:', video_probe['estado'], flush=True)
            page.screenshot(path=artifacts / 'video-provedor.png')
            go('#catalog', 'catalog')
            go('#listen/140', 'listen')

        # Falha de provedor induzida separadamente da reprodução real do OGG.
        page.reload()
        page.route('https://www.youtube.com/iframe_api', lambda route: route.abort())
        page.route('https://www.youtube-nocookie.com/**', lambda route: route.abort())
        choices = page.locator('[data-video-choice]')
        choices.first.click()
        iframe = page.locator('#roomVideo iframe')
        expect(iframe).to_have_attribute('referrerpolicy', 'strict-origin-when-cross-origin')
        first = iframe.get_attribute('src')
        assert first.startswith('https://www.youtube-nocookie.com/embed/')
        expect(page.locator('#roomVideo [role=status]')).to_contain_text('Não foi possível verificar')
        expect(page.locator('#roomVideo a')).to_be_visible()
        expect(page.get_by_role('button', name='Ouvir áudio aberto')).to_be_visible()
        go('#listen/12', 'listen')
        assert choices.count() >= 2
        choices.first.click()
        first = iframe.get_attribute('src')
        choices.nth(1).click()
        assert iframe.get_attribute('src') != first
        expect(choices.first).to_have_attribute('aria-pressed', 'false')
        expect(choices.nth(1)).to_have_attribute('aria-pressed', 'true')

        page.set_viewport_size({'width': 390, 'height': 844})
        for route, section in (('', 'home'), ('#catalog', 'catalog'), ('#bwv/140', 'detail'),
                               ('#listen/140', 'listen'), ('#calendar', 'calendar')):
            go(route, section)
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), route
            page.screenshot(path=artifacts / f'{section}-mobile.png')
        assert not errors, errors
        assert not bad_responses, bad_responses
        result = 'aprovado'
    except Exception as error:
        location = next(frame for frame in reversed(traceback.extract_tb(error.__traceback__))
                        if frame.filename == __file__)
        result = f'falhou na linha {location.lineno} ({type(error).__name__})'
        if not page.is_closed():
            state = page.evaluate("""() => {
                const audio = document.querySelector('#nativeAudio');
                return audio && {
                    error: audio.error?.code, time: audio.currentTime, duration: audio.duration,
                    paused: audio.paused, ready: audio.readyState, network: audio.networkState,
                    vorbis: audio.canPlayType('audio/ogg; codecs="vorbis"')
                };
            }""")
            if state:
                result += ' · estado do áudio ' + json.dumps(state, ensure_ascii=False)
        raise
    finally:
        if os.environ.get('GITHUB_ACTIONS') == 'true':
            print(f'::notice title=Homologação {args.browser}::{result}. Movimentos reproduzidos: {played}.')
            if video_probe:
                print('::notice title=YouTube BWV 140::' + video_probe['estado'])
        (artifacts / 'diagnostico.json').write_text(json.dumps({
            'resultado': result, 'movimentos_reproduzidos': played, 'erros_js': errors,
            'requests_falhas': requests, 'respostas_http_falhas': bad_responses,
            'console_erros': console_errors, 'tentativa_video': video_probe,
        }, ensure_ascii=False, indent=2), encoding='utf-8')
        browser.close()

print(f'Fluxos HTTP concluídos em {args.browser}. Movimentos reproduzidos: {played}.')
