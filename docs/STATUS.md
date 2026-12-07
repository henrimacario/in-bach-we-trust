# Status — 03/12/2026

- Baseline main: d3327746badf212ee51cea6ab6523824bbb87552.
- Publicação GitHub Pages confirmada pelo workflow 47162722562: https://henrimacario.github.io/in-bach-we-trust/
- Build confirmou 11/11 mídias, inclusive 7/7 faixas BWV 140 com tamanho e SHA-1 verificados.
- O acesso direto ao endereço publicado não pôde ser validado neste ambiente. A integridade não prova reprodução.
- Branch fix/homologacao-player: modo estrito do preparador, smoke test Chromium de navegação, áudio por HTTP, pausa/retomada, troca de faixa e persistência, estrutura de vídeo, responsividade básica. CI executa antes de publicação; PR não publica.
- CSS e estrutura visual preservados. index.html recebeu correções pontuais de texto, créditos OGG, link relativo para midias-status.json e estado de encerramento do player. Nenhum dado descartado.
- Execução 47164943181: preparo 11/11 OK; instalação do Playwright falhou em Ubuntu 26.04. Corrigido em acd4613 com Ubuntu 24.04 e venv.
- Execução 47165872866: Chromium instalado; busca, abas, calendário, sete faixas OGG locais (currentTime > 0,3 s), pausa/retomada, anterior/próxima, persistência e encerramento passaram. Iframe e link alternativo presentes. Falha do teste no seletor ambíguo de dois links #home, antes do teste mobile. Corrigido em 104416c. A execução completa do novo código ainda requer verificação.
- Durações efetivas registradas pelo navegador (s): 335,07; 62,73; 349,52; 266,78; 61,36; 331,74; 95,80. Não equivalem a uma escuta integral nem comprovam reprodução em outros navegadores.
- Vídeo: teste estrutural do iframe e link alternativo, não reprodução efetiva. Permanecem pendentes validação real em ambiente publicado, vídeo, Firefox/WebKit e avaliação editorial.
- Não ampliar catálogo até concluir a homologação da ficha-piloto.

## Continuidade após a publicação de 29ff7b9

O PR #2 foi integrado pelo proprietário durante a estabilização e o [workflow da main](https://github.com/henrimacario/in-bach-we-trust/actions/runs/47167527125) concluiu o deploy do commit 29ff7b9. A CI do mesmo commit confirmou os sete áudios e o layout em seis larguras. A URL pública segue inacessível a partir do proxy desta instância, que retornou 403 antes de chegar ao Pages.

O PR #1 incorporou essa main e conservou seu layout e pipeline. Restaram duas correções localizadas: mostrar o estado de detalhe sem obra em `#detail` e indicar falhas reais ou timeout na incorporação do vídeo, oferecendo a fonte original e o áudio aberto já creditado. O smoke test verifica o caminho alternativo após bloquear o provedor de modo controlado.

No protótipo anterior do PR #1, a [execução 47165775994](https://github.com/henrimacario/in-bach-we-trust/actions/runs/47165775994) comprovou sete áudios via HTTP no Chromium e WebKit, incluindo pausa, retomada, troca e encerramento. A tentativa real do vídeo da BWV 140 recebeu erro do YouTube. O Firefox headless não avançou o relógio na primeira execução. Esses resultados se referem àquela revisão, que tem [pacote](https://github.com/henrimacario/in-bach-we-trust/actions/runs/47165775994/artifacts/15753479849) e [evidências](https://github.com/henrimacario/in-bach-we-trust/actions/runs/47165775994/artifacts/15756995078) próprios.

## Integração com o percurso de Advento e Natal

O PR #1 foi atualizado sobre a main em `e81199d`, preservando as mudanças editoriais do PR #3, incluindo a nova ficha da BWV 40 e seus oito movimentos. O build estrito local verificou as 11 mídias. A suíte Chromium passou com a reprodução dos sete movimentos da BWV 140, o fallback de vídeo, a navegação pelo percurso e as seis larguras testadas.

## Retomada editorial de 07/12/2026

Base `24b7a17`. O lote modular de dez fichas incorpora contextos, transcrições históricas, traduções PT/EN de trabalho e 58 análises por movimento sem modificar o protótipo visual. Reforçamos a validação dos campos e a correspondência entre o relatório compilado e a interface. O fluxo de pesquisa pode reaproveitar artefatos anteriores e mantém candidatos fora do site. Proveniência, escopo e pendências editoriais estão em [ACERVO.md](ACERVO.md).
