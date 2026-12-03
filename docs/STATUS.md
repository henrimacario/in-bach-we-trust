# Estabilização e homologação

## Referência e diagnóstico

Checkout inicial `d3327746badf212ee51cea6ab6523824bbb87552`, com baseline editorial anterior `1789273bb28a7698679188df7d76fa4fd1ed84de`. A execução [47161020459](https://github.com/henrimacario/in-bach-we-trust/actions/runs/47161020459) concluiu o build e falhou em `configure-pages`, antes de `deploy-pages`. A API do GitHub confirmou Pages em modo GitHub Actions e regra de publicação restrita a `main`.

No build inicial servido via HTTP, o cabeçalho apareceu a 1280 e 390 px. A rota `#detail` abriu vazia. O movimento 1 tocou no Chromium. O movimento 2 apresentou erro de mídia 4 após o proxy negar acesso ao Wikimedia Commons. A preparação inicial saiu com sucesso apesar de verificar apenas 1/11 arquivos. O servidor HTTP simples respondeu 200 a solicitações `Range`, e o Chromium estimou inicialmente 335 s para o movimento 1, cuja duração real é 347,324 s.

## Alterações

- Montagem automática do OGG original em `dist`, a partir das 12 partes numeradas, com tamanho e SHA-1 conferidos. O modo `--require-audio` exige os sete movimentos e sempre deixa o relatório de integridade. As quatro partituras têm fallback para a fonte original.
- Navegação inválida exibe estado vazio. O player indica pausa e conserva o acesso aos créditos e à fonte. A sala aponta para o relatório existente e identifica a gravação como OGG original.
- O vídeo usa o embed oficial de privacidade aprimorada, com referrer e sinais do YouTube IFrame API. A tela oferece fonte original e, na BWV 140, áudio aberto quando houver erro ou timeout.
- O workflow roda na branch de estabilização, em PRs e na `main`. A publicação usa o artefato validado e a ação oficial de deploy apenas na `main`. O servidor de testes tem suporte a solicitações parciais HTTP.

## Validação nesta instância

```sh
python3 prepare.py --offline
# Em outro terminal, iniciar o servidor a partir deste checkout:
npx --yes serve@14.2.4 --no-clipboard --no-port-switching --listen tcp://0.0.0.0:3001 dist
python3 tests/browser.py --offline --executable /usr/bin/chromium --url http://127.0.0.1:3001/
python3 prepare.py --offline --require-audio  # nesta condição, saída esperada 1
```

Chromium 156 verificou cabeçalho, navegação, busca, filtros e estados vazios, detalhes, abas, idioma, links das partituras, calendário e largura móvel. O movimento 1 respondeu via HTTP com MIME `audio/ogg`, tamanho de 6.705.896 bytes e SHA-1 `58d7e9c0ffe6b5573195769c7d9c273f400de7da`. O navegador leu metadados (347,327 s), reproduziu com avanço do relógio, pausou e retomou. A suíte induziu falhas para verificar nova tentativa de áudio, fontes alternativas e troca de interpretação na BWV 12. Capturas e diagnóstico de navegador são gerados em `test-results/`.

O proxy desta instância respondeu 403 ao tráfego para Wikimedia, YouTube e a URL pública de Pages. O Chromium confirmou o fallback após a tentativa real de vídeo rejeitada pelo túnel. O suporte a OGG depende do navegador e do sistema, especialmente em versões antigas do Safari. O fallback conserva as fontes creditadas.

## GitHub Actions

A [execução 47164569725](https://github.com/henrimacario/in-bach-we-trust/actions/runs/47164569725) do [PR #1](https://github.com/henrimacario/in-bach-we-trust/pull/1) concluiu com sucesso o gate de mídia e a suíte real em Chromium. A suíte em modo completo verifica o SHA-1, o MIME e a reprodução dos sete movimentos via HTTP, a pausa e a retomada por faixa, a navegação e o encerramento do sétimo. O job publicou [o pacote validado](https://github.com/henrimacario/in-bach-we-trust/actions/runs/47164569725/artifacts/15755113138) e [as evidências](https://github.com/henrimacario/in-bach-we-trust/actions/runs/47164569725/artifacts/15755446466). Uma etapa complementar do workflow exercita Firefox e WebKit e registra uma tentativa de vídeo real no Chromium. O deploy público e a validação no endereço do Pages dependem da aprovação e integração do PR na main.
