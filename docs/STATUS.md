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

## Consolidação editorial — 07/12/2026

- Baseline: 24b7a1737666ac379e0e58d0b28a6e26ec166c24.
- PRs #14–29 reunidos em 44 arquivos JSON novos, sem alteração do código ou layout. BWV 72 preexistente preservada. Contagem registrada nos lotes: 73 estudos preliminares e 487 movimentos.
- Verificação de caminhos únicos e preservação dos blobs originais realizada; CI integrado e verificação completa de IDs ainda pendentes. Os PRs individuais permanecem abertos.
- PR #13 separado por conter alterações de pipeline e testes. Revisão especializada, confirmação de direitos e testes reais de reprodução permanecem necessários. BWV 69a e BWV 11 requerem inclusão específica no catálogo.

- Lote 17: BWV 33, 77 e 164 acrescentadas (18 movimentos), com releitura dos campos estruturais concluída. Total acumulado registrado: 76 estudos e 505 movimentos; 45 novos arquivos JSON. Os 16 lotes anteriores passaram no CI individual. CI do conjunto ainda pendente. Próximo lote: BWV 25, 78 e 17.

- Lote 18: BWV 17, 25, 78, 51, 99 e 138 (38 movimentos), 14º e 15º domingos após a Trindade. Total registrado: 82 estudos novos, 543 movimentos, 47 novos JSONs. CI integrado do lote 17 aprovado em 6b11f1b; arquivos do lote 18 relidos e validados estruturalmente. CI atualizado, revisão especializada e reprodução incorporada pendentes. Próximas: BWV 161, 95, 8, 27, 148 e 114.

- Lote 19: BWV 8, 27, 95, 114, 148 e 161 (38 movimentos), 16º e 17º domingos após a Trindade. Total registrado: 88 estudos novos, 581 movimentos, 50 novos JSONs. Lote 18: CI ainda não confirmado no commit 4e0deec. Lote 19: releitura e validação estrutural concluídas; CI atualizado, revisão especializada e reprodução incorporada pendentes. BWV 161: data provável de 1716 e divergência de Bischof; BWV 148: duas alternativas para coral sem texto original transmitido. Próximas: BWV 47, 96, 169, 48, 5 e 56.

- Lote 20: BWV 47, 96, 169, 48, 5 e 56 (37 movimentos), 17º a 19º domingos após a Trindade. Total acumulado registrado: 94 estudos novos, 618 movimentos, 52 novos JSONs. Libretos consultados em Bischof; páginas oficiais Bachipedia identificadas. BWV 47: variante de órgão/violino; BWV 96: cantus firmus no contralto; BWV 169: relação com BWV 1053; BWV 48: variante textual sinalizada; BWV 5: viola solo; BWV 56: metáfora marítima. CI do lote 19 antes deste commit: in_progress. Dois arquivos de estudos e atualização de status agrupados em um único commit para reduzir cancelamentos do CI. Revisão especializada, CI integrado, direitos e reprodução incorporada pendentes. Próximas: BWV 162, 180, 49, 109, 38 e 98.

- Lote 21: BWV 162, 180, 49, 109, 38 e 98 (36 movimentos), 20º e 21º domingos após a Trindade. Total acumulado registrado: 100 estudos novos, 654 movimentos, 54 novos JSONs. Seis libretos de Bischof consultados; referências de concerto Bachipedia e All of Bach identificadas. BWV 162: datação debatida; BWV 180: coral eucarístico e BWV 654; BWV 49: diálogo e BWV 1053; BWV 38: quatro trombones; BWV 98: sem coral final independente. CI do lote 19 aprovado; CI do lote 20 antes deste commit: success. Revisão especializada, CI integrado atualizado e reprodução incorporada pendentes. Próximas: BWV 188, 89, 115, 55, 163 e 139.

- Lote 22: BWV 188, 89, 115, 55, 163 e 139 (35 movimentos), 21º a 23º domingos após a Trindade. Total acumulado registrado: 106 estudos novos, 689 movimentos, 56 novos JSONs. Seis libretos históricos consultados diretamente em Bischof; referências oficiais Bachipedia e Netherlands Bach Society localizadas. BWV 188: sinfonia fragmentária e relação com BWV 1052; BWV 163: coral com contínuo preservado; BWV 139: lacunas instrumentais; BWV 55: vídeo oficial identificado, reprodução incorporada não testada. CI integrado do lote 21 aprovado. Revisão especializada, CI atualizado e reprodução incorporada pendentes.

- Lote 23: BWV 52, 60, 26, 116 e 70 (34 movimentos), 23º a 26º domingos após a Trindade. Total acumulado registrado: 111 estudos novos, 723 movimentos, 58 novos JSONs. Libretos de Bischof consultados diretamente; páginas de concerto Bachipedia e All of Bach localizadas. BWV 52: relação BWV 1046a; BWV 60: interlocutores identificados e coral final; BWV 26: fugacidade; BWV 116: oração pela paz; BWV 70: versão de Leipzig em duas partes, distinta de BWV 70a. CI integrado do lote 22 aprovado; revisão editorial, CI atualizado e reprodução incorporada pendentes. Verificar lacunas restantes do calendário antes de declarar o ciclo completo.

- Lote 24: BWV 18, 84 e 90 (15 movimentos). Total acumulado registrado: 114 novas fichas, 738 movimentos, 59 novos JSONs. CI do lote 23 aprovado. Catálogo base: 207 entradas, 26 estudos embutidos; 115 estudos modulares estimados por IDs dos nomes de arquivo após este lote, incluindo BWV 72 preexistente. Contagem por nomes de arquivo precisa ser confirmada pela compilação. PR #13 separado; não duplicar seus estudos. Fontes Bischof abertas e textos históricos confrontados, páginas oficiais de concerto verificadas. BWV 18: distinção Weimar/Leipzig e contextualização da ladainha; BWV 90: divergência de data no texto introdutório da Bachipedia; BWV 84: autoria do libreto discutida. CI atualizado e reprodução incorporada ainda não verificados. Sem publicação.

- Lote 25: BWV 92, 126, 181, 7, 30 e 167 (44 movimentos). Total acumulado registrado: 120 novos estudos, 782 movimentos, 61 novos JSONs. CI integrado do lote 24 aprovado. Textos históricos diretamente consultados em Bischof; cinco páginas Bachipedia e gravação Emmanuel Music Boston para BWV 167 localizadas. BWV 126: contextualização da polêmica confessional; BWV 181: parte instrumental do terceiro movimento a conferir na edição; BWV 30: estreia e autoria não definitivas, relação com BWV 30a. CI atualizado, revisão especializada e reprodução incorporada pendentes. Sem alteração de layout ou publicação.

## Integração técnica do lote consolidado

O [PR #13](https://github.com/henrimacario/in-bach-we-trust/pull/13) foi publicado em `2ef8461`. O [deploy](https://github.com/henrimacario/in-bach-we-trust/actions/runs/47893375731) confirmou 37 estudos preliminares e 232 movimentos. O lote consolidado recompila sobre essa base com 157 estudos preliminares, 1.014 movimentos e 50 registros na fila. Esse resultado é de integração local. A publicação do lote depende da saída do rascunho e da validação do commit final.

- Lote 26 (primeira parte): BWV 10 e 50, 8 movimentos. Libretos históricos e páginas oficiais All of Bach consultados. BWV 50: autoria, datação e natureza da obra discutidas; único movimento transmitido. Base consolidada anterior: 157 estudos, 1014 movimentos; previsão após inclusão: 159 estudos, 1022 movimentos, 48 entradas na fila. CI atualizado, revisão especializada e reprodução incorporada pendentes. Próximas: BWV 147, 19, 130 e 149. Sem publicação ou mudança de layout.

- Lote 26 (continuação): BWV 19, 130 e 149, 20 movimentos. Libretos originais consultados em Bischof e referências de concerto verificadas na Bachipedia. Total projetado na integração: 162 estudos, 1042 movimentos, 45 entradas na fila. Traduções próprias; revisão especializada e reprodução incorporada pendentes. BWV 147 pendente por falha na preparação do arquivo. Sem alteração visual ou publicação.

- Continuação: BWV 147 — pesquisa histórica e referências confirmadas em 07/12/2026; estrutura dos dez movimentos e créditos do concerto registrados em data/research/bwv147.json, fora da contagem de fichas completas. Transferência integral do texto falhou repetidamente; não se declara estudo concluído. Foram reabertas as páginas de Bischof e Bachipedia das BWV 19, 130 e 149 e conferidos os textos alemães e a formação por movimento. A verificação automatizada de libretos foi acrescentada em audit_libretti.py, com cinco casos de teste em test_audit_libretti.py; comparação integral do acervo e execução de testes ainda pendentes. A validação estrutural anterior não demonstra fidelidade textual nem reprodução. Não houve publicação nem mudança visual.

- BWV 147: traduções de trabalho PT/EN, análise e roteiro de escuta dos dez movimentos acrescentados à pesquisa em data/research/bwv147.json; contexto e referências oficiais de concerto reconferidos. Vídeo integral oficial Netherlands Bach Society identificado. Envio do libreto alemão integral interrompido novamente; ficha permanece fora do importador e da contagem. Totais projetados mantidos em 162 estudos e 1.042 movimentos. CI anterior concluiu startup_failure (run 47900177439), sem comprovação de testes executados; CI atualizado, revisão especializada e reprodução incorporada pendentes. Sem alteração visual ou publicação.

- Retomada BWV 147: reconferidos libreto histórico Bischof e texto original All of Bach. Nova ferramenta complete_bwv147.py monta ficha candidata a partir do JSON histórico de staging e da pesquisa preservada, valida dez movimentos, numeração, incipits, proveniência e estrutura, impede escrita direta em data/studies e exige revisão. Cinco testes unitários adicionados em test_complete_bwv147.py e incluídos na homologação. Comando: python3 stage_libretti.py --ids 147 --limit 1; depois python3 complete_bwv147.py --candidate editorial-staging/bwv-147.json. A obtenção do candidato e os testes reais não foram executados nesta sessão por indisponibilidade de rede no ambiente; CI anterior 47900453759 falhou na inicialização, sem jobs. Não contabilizar BWV 147 como concluída. Sem publicação ou mudança de layout.
