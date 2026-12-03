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
