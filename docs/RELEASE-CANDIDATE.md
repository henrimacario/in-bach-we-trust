# Candidato consolidado — In Bach We Trust

## Baseline validada
Commit c2b189881ad64e4d427c432549034f334ec8160a; fluxo 48793667253, job 150013044931.
Sete fluxos aprovados; 207 fichas principais e duas complementares (1.430 movimentos), 12 mídias verificadas, oito movimentos com reprodução nativa real. O teste Chromium validou navegação, busca, layout responsivo e persistência. O deploy foi ignorado, conforme esperado para a branch de revisão. Não equivale à validação de todos os vídeos externos nem a revisão filológica independente.

## Entrega
O workflow gera, após testes bem-sucedidos, um artefato `in-bach-we-trust-candidato` contendo o ZIP do diretório estático já compilado e um manifesto SHA-256. O arquivo principal está na raiz do ZIP. Preserva créditos, fontes, licenças e mídias verificadas. O artefato tem retenção de 30 dias e pertence ao repositório público: **não é um canal privado de distribuição**.

## Hospedagem
O site anterior está em GitHub Pages público; a branch de revisão não deve ser mesclada automaticamente. Para hospedagem restrita, utilizar ambiente com autenticação e autorização no servidor para todos os arquivos, inclusive áudio, imagens e JSON, com HTTPS. Não usar senha JavaScript, URL não divulgada ou robots.txt como proteção. GitHub Pages privado exige organização com Enterprise Cloud (https://docs.github.com/en/enterprise-cloud@latest/pages/getting-started-with-github-pages/about-privately-published-github-pages-sites). Não foram contratados serviços, criadas contas nem alterada a visibilidade.

## Gate de aceitação
- Confirmar a geração do pacote e SHA-256 do ZIP.
- No destino autorizado, validar autenticação, negação de acesso anônimo aos arquivos e reprodução dos áudios locais após login.
- Verificar navegação em desktop e celular reais; testes responsivos em Chromium não são testes em todos os dispositivos.
- Informar a limitação persistente do YouTube (erro 150 inclusive no controle); alternativas institucionais e links externos sem certificação integral.
- Preservar o aviso de traduções preliminares; revisão independente pendente.
- Entregar URL apenas após verificação de acesso efetivamente restrito. Não substituir a versão pública sem autorização.

## Lote 107 — separação dos fluxos
A comparação entre main e editorial identificou seis commits exclusivos de main, todos no workflow pages.yml. O merge de main **na branch editorial** preserva seu workflow público exatamente como está e mantém os 207+2 estudos. O novo `candidate.yml` é acionado por push na branch editorial; realiza os testes e empacota o build, sem job de deploy. Não mesclar a PR #30 para main: a rotina pública existente foi desenhada para uma raiz estável e beta antiga e precisa de uma decisão explícita antes de qualquer futura alteração de publicação. O pacote não é privado. As quatro novas verificações de empacotamento ainda precisam de execução. Lote 106 não tinha execução encontrada para seu SHA; não atribuir aprovação a ele.


## Lote 117 — candidato aprovado em 14/12/2026

- Commit do build homologado: `6bcecf31b7263538d39772ff9f54da3c391ff675`.
- [Execução aprovada](https://github.com/henrimacario/in-bach-we-trust/actions/runs/49350607242), job 151870541656.
- [Pacote consolidado](https://github.com/henrimacario/in-bach-we-trust/actions/runs/49350607242/artifacts/16791935663) e [capturas desktop/mobile](https://github.com/henrimacario/in-bach-we-trust/actions/runs/49350607242/artifacts/16790197213).
- SHA-256 do ZIP interno `in-bach-we-trust.zip`: `ab3e30210fb7af449583dee81fe59a9141fe53479ebc8f2f15fd032a45313b0d`.
- 207 fichas principais (1.413 movimentos) e duas complementares (17 movimentos); 12/12 mídias verificadas. Chromium aprovou reprodução de áudio local durante navegação, fontes externas BWV 143/179/186 nas duas rotas e seis rotas em seis resoluções (320, 390, 768, 1024, 1440, 1920 px). O teste de persistência do iframe ocorreu com provedor bloqueado, não certifica vídeo real.
- [Sondagem externa](https://github.com/henrimacario/in-bach-we-trust/actions/runs/49349207215): erro 150 nas duas cantatas amostradas e no controle oficial; não confundir aprovação do job de diagnóstico com reprodução aprovada.
- O pacote é uma prévia baixável, não uma URL privada de hospedagem. Nenhum deploy solicitado. Este registro documental não altera o build homologado.

### Como experimentar localmente (Windows)

1. Entrar no GitHub e baixar o artefato do candidato. Extrair o ZIP externo e depois o arquivo interno `in-bach-we-trust.zip`.
2. Opcionalmente, verificar o ZIP interno antes de extrair no PowerShell: `Get-FileHash .\in-bach-we-trust.zip -Algorithm SHA256` e comparar com o valor acima.
3. Na pasta extraída que contém `index.html`, abrir um terminal e, caso Python 3 esteja instalado, executar `py -m http.server 8000 --bind 127.0.0.1`. Abrir http://127.0.0.1:8000/ no navegador. Encerrar com Ctrl+C. Não expor o servidor à rede.
4. Conferir a BWV 140 (áudio local, pausa, troca de faixa e navegação nas abas), BWV 147 (coral final, não integral) e BWV 143/179/186 (atalhos externos). Testar em navegador convencional; não atribuir aprovação antes de observar os resultados.

### Fontes alternativas — conferência de 14/12/2026

- BWV 143: [Bach Cantatas Website — exemplos musicais](https://bach-cantatas.com/Mus/BWV143-Mus.htm) lista Leonhardt (13:09) e Leusink (14:02); a página restringe redistribuição e uso comercial. Direitos das gravações e funcionamento dos formatos legados não confirmados. Não copiar, incorporar, nem promover a player integral. [Challenge Records, volume 21, Ton Koopman](https://www.challengerecords.com/products/1166022848136) confirma os sete movimentos (disco 2, faixas 13–19), alternativa comercial de referência.
- BWV 179 e 186: [BIS-CD-951 — catálogo Naxos/BIS](https://www.naxos.com/CatalogueDetail/?id=BIS-CD-951) e [eClassical](https://www.eclassical.com/eclassical/conductors/suzuki-masaaki/js-bach-cantatas-vol10-bwv-179-105-186) confirmam a edição de Masaaki Suzuki com Bach Collegium Japan. Acesso integral gratuito não confirmado; não contabilizar como player.
- Permanecem pendentes reprodução real dos vídeos externos, revisão filológica independente e validação em dispositivos reais. Nenhuma mídia de terceiros foi transferida.


## Lote 129 — fase de acabamento (14/12/2026)

Decisão do projeto: interromper expansão de funcionalidades; priorizar revisão editorial e estabilidade. A revisão visual será uma fase separada, discutida com o responsável antes de alterar a identidade. Sem deploy ou merge para main.

### Baseline funcional mais recente confirmada

- Lote 124, commit `155cfb895e452192a2cdfa94f0e1c40b302dd748`, [run 49355637045](https://github.com/henrimacario/in-bach-we-trust/actions/runs/49355637045), job 151888678099.
- [ZIP aprovado](https://github.com/henrimacario/in-bach-we-trust/actions/runs/49355637045/artifacts/16791434692); [capturas](https://github.com/henrimacario/in-bach-we-trust/actions/runs/49355637045/artifacts/16793027050). SHA-256 do ZIP interno: `b7441230120783f898f59827086bb2e59fba7fd6c50c73aad1573fa4cc6ca603`.
- Lote 128: 6 de 7 fluxos PR concluídos com sucesso na consulta inicial; homologação e pacote ainda não confirmados. O índice de 11 melodias / 64 movimentos não integra o ZIP do lote 124.

### Fila de acabamento editorial

[Audição e acervo — auditoria histórica do lote 128](https://github.com/henrimacario/in-bach-we-trust/actions/runs/49357072182), job 151893696955: 1342 correspondências normalizadas, 35 diferenças menores, 25 instrumentais a conferir, 5 diferenças de apresentação, 5 casos prioritários e 1 lacuna documentada. Total 1413; as 17 peças complementares não estão nesta comparação. Oito grupos de texto idêntico consistentes, sem divergências. Não é medida de exatidão das traduções.

1. Triar os cinco casos prioritários por fonte/versão e registrar decisão individual; não preencher lacunas históricas.
2. Conferir as 35 diferenças menores, distinguir ortografia, rubricas e variantes substanciais; revisar traduções correspondentes quando necessário.
3. Conferir os 25 movimentos instrumentais e cinco casos de apresentação, mantendo os créditos.
4. Preservar as fichas complementares e o aviso de revisão independente pendente.
5. Nova fila `historical_review_queue` no relatório do script audit_catalog.py: IDs, movimentos, categorias e similaridade, sem alterar o conteúdo editorial; aguarda execução.
6. [Amostra remota do lote 128](https://github.com/henrimacario/in-bach-we-trust/actions/runs/49357072322): seis erros 150 incluindo o controle oficial. Não certifica reprodução externa, nem prova indisponibilidade universal.
7. A revisão visual torna-se pertinente após a triagem editorial e aprovação dos testes da interface atual; discutir antes de alterar o layout. Rever hierarquia, legibilidade, navegação mobile e acessibilidade sem ampliar escopo.
8. Publicação permanece fora desta fase; validação em dispositivos reais e revisão musicológica/filológica independente continuam pendentes.
