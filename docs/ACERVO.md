# Acervo integral — In Bach We Trust

Objetivo: estudar todas as cantatas sacras e profanas, variantes, fragmentos e obras perdidas, sem apresentar reconstruções ou atribuições discutidas como originais.

## Estado desta etapa
- 207 registros no catálogo numérico existente; 27 estudos preliminares publicados e 174 movimentos. O PR #11 foi integrado em 03dc5b7; deploy 47324037275 aprovado.
- A série atual não representa todos os identificadores históricos ou alfanuméricos: reconciliar o inventário com Bach Digital e catálogo BWV antes de declarar cobertura integral.
- Separar cobertura estrutural de revisão histórico-musical e filológica, disponibilidade de fontes e efetiva reprodução. Não confundir vídeo vinculado com audição testada.
- Publicar lotes pequenos após testes. Manter identidade visual aprovada, sem alterações estéticas incidentais.

## Critérios editoriais por ficha
1. Identificação, datação, gênero, ocasião, autoria e estado de preservação; incertezas assinaladas.
2. Contexto, forma, instrumentação e análise própria; fundamentação bíblica quando pertinente.
3. Cada movimento preservado: título, forma, formação, comentário, guia de escuta, texto histórico em domínio público e traduções próprias PT/EN. Movimento puramente instrumental: indicar ausência de texto; fragmentos e lacunas explicitados.
4. Partitura/referência de edição, fontes primárias e bibliografia; gravações com proveniência e permissões. Não baixar/republicar áudio protegido; usar links oficiais ou incorporação autorizada.
5. Verificação da estrutura automatizada; revisão do original e da tradução por comparação com fontes; revisão especializada distinta. Testar mídia de fato quando possível.
6. Obras perdidas: ficha documental, não inventar texto ou música; obras profanas: contexto literário e circunstancial em vez de impor leitura litúrgica.

## Próximos conjuntos
- Ano-Novo: BWV 16, 41 e 171 em homologação; BWV 190 (transmissão incompleta) e BWV 143 (autenticidade discutida) exigem tratamento documental. Depois, Epifania, Quaresma, Páscoa, Pentecostes, Trindade e festas.
- Cantatas profanas, variantes e registros documentais.
- Ampliar gravações de licença aberta por lote, com créditos e checagem de arquivos.
- Consolidar acompanhamento de cobertura por status e revisão editorial.

Fontes orientadoras: https://www.bach-digital.de/ ; https://sites.ualberta.ca/~wfb/cantatas/ ; https://www.bach-cantatas.com/ ; https://imslp.org/ ; https://www.bachvereniging.nl/en/allofbach ; https://bachipedia.org/ . Traduções de trabalho, não revisadas por especialista.

## Evidências da etapa
- Lote natalino PR #4: execução 47172911441 aprovada; publicação 47173234207 aprovada (13 estudos).
- Lote Ano-Novo: libretos e formações consultados em https://sites.ualberta.ca/~wfb/cantatas/16.html , /41.html e /171.html; análise e gravações oficiais em Bachipedia e All of Bach. Datação BWV 171 explicitamente incerta. Traduções próprias de trabalho. Vídeos vinculados, reprodução não comprovada. Nenhum novo áudio hospedado.

## Lote documental de Ano-Novo
- BWV 16, 41 e 171: homologação 47174016116 aprovada; PR #5 integrado em 288a45a.
- BWV 143: sete movimentos transcritos e traduzidos; autoria e finalidade original discutidas, associação ao Ano-Novo apenas textual. Sem áudio ou vídeo gratuito validado; discografia referenciada. Mantida exclusão das atribuições litúrgicas seguras do calendário.
- BWV 190: sete movimentos, dois parcialmente preservados. Vídeo de Herreweghe/Collegium Vocale Gent vinculado; edição da reconstrução ainda não identificada, playback não confirmado. Fontes de texto histórico: Bischof, Universidade de Alberta; contexto: Schulze (Illinois), Emmanuel Music, Carus e IMSLP.
- Total na branch: 18 estudos e 118 movimentos; testes estruturais e browser pendentes. Traduções próprias preliminares.

## Epifania
- PR #7 (BWV 143/190) aprovado na execução 47179075911 e integrado em f03440f.
- BWV 65 e 123: 13 movimentos novos, transcrições históricas consultadas em https://sites.ualberta.ca/~wfb/cantatas/65.html e https://sites.ualberta.ca/~wfb/cantatas/123.html. Traduções próprias PT/EN; fontes oficiais https://www.bachvereniging.nl/en/bwv/bwv-65 e https://bachipedia.org/en/werke/bwv-123-liebster-immanuel-herzog-der-frommen-2/. A instrumentação adicional do último coral BWV 65 não está transmitida.
- Total na branch: 20 estudos preliminares e 131 movimentos. Vídeos vinculados; playback e revisão especializada pendentes. Sem novos áudios nativos. Próximas: domingos após Epifania.

## Primeiro domingo após a Epifania
- PR #8: homologação 47179835569 aprovada e integrado em efe3765.
- BWV 32, 124 e 154: 20 movimentos novos; texto histórico e formação instrumental conferidos nas fichas de Bischof (https://sites.ualberta.ca/~wfb/cantatas/32.html, /124.html e /154.html); contextualização e referências de gravações consultadas nas páginas oficiais All of Bach e Bachipedia, e análises Mincham/BCW. Traduções próprias preliminares PT/EN. Concertos externos referenciados, sem novos arquivos de áudio nem playback testado.
- Total: 23 estudos preliminares e 151 movimentos na branch. Testes estruturais/browser pendentes. Próximo lote: segundo domingo após Epifania.

## Segundo domingo após a Epifania
- PR #9: homologação 47184217478 aprovada, integrado em 8892b62.
- BWV 3, 13 e 155: 17 movimentos, libretos históricos e instrumentação conferidos nas páginas de Bischof (https://sites.ualberta.ca/~wfb/cantatas/3.html, /13.html e /155.html). Traduções próprias preliminares PT/EN. Concertos oficiais referenciados em Bachipedia e All of Bach; vídeo BWV 155 identificado no canal oficial. Sem áudio nativo novo; reprodução externa e revisão especializada pendentes.
- Total: 26 estudos preliminares e 168 movimentos na branch. Testes estruturais/browser pendentes; próximo lote: terceiro domingo após Epifania.

## Pipeline editorial — 04/12/2026

- A automação noturna não acrescentou commits; o deploy de 26 fichas (47186479531) foi aprovado. Acelerar a preparação sem mascarar lacunas.
- Manter as 26 fichas legadas em index.html; novos estudos em data/studies/*.json, cada arquivo um array de patches por BWV. O pipeline editorial.py valida campos e mescla os dados no build, sem reescrever a interface nem substituir estudos existentes. Fontes existentes são preservadas.
- Rodar `python3 -m unittest discover -s tests -p test_editorial.py -v` e `python3 prepare.py --strict`. O build gera dist/acervo-status.json com contagens e fila de obras restantes; não confundir integridade estrutural com revisão acadêmica.
- Preparar fontes em lotes de até 40 obras via workflow "Preparar lote editorial" ou `python3 stage_libretti.py --limit 30`. Também aceita `--ids 73 111 156`. A API documentada https://bachcantatatexts.org/Pages/using.htm fornece JSON por obra. A rotina preserva o texto original consultado, registra URL, créditos e hash, e descarta traduções/anotações modernas. Não publica os candidatos; variantes divergentes e falhas de rede exigem pesquisa. Importação não equivale a estudo concluído.
- O workflow editorial separado produz o artefato candidatos-editoriais (relatório e fontes em preparação). Nenhuma chave paga, backend ou modificação de layout necessária. Nesta sessão o acesso externo ao JSON não funcionou; validar a obtenção no CI. Não declarar candidatos obtidos antes da execução real.
- Piloto modular BWV 72: 6 movimentos, texto original conferido em https://sites.ualberta.ca/~wfb/cantatas/72.html, traduções próprias de trabalho, análise, fontes e referência discográfica; áudio ainda em curadoria. BWV 73, 111 e 156 permanecem pendentes.

## Preparação integral das fontes
- Primeiro lote: execução 47323538921 confirmada; 26 candidatos de 30, quatro pendências. Artefato 15837005485. Homologação estrutural de 27 estudos e reprodução BWV 140: execução 47323538603 aprovada.
- Novo workflow Preparar acervo restante: stage_all_libretti.py percorre todos os registros ainda sem estudo em grupos sequenciais de 30, produzindo relatórios e artefatos de pesquisa com origem e hash. Falhas e versões divergentes ficam na fila manual; nenhuma ficha é publicada automaticamente.
- A execução integral ainda não foi confirmada. BWV 73, 111 e 156: fontes de libreto e instrumentação consultadas em https://sites.ualberta.ca/~wfb/cantatas/73.html, /111.html e /156.html. Estudos completos ainda pendentes. Gravação BWV 156 localizada em https://www.bachvereniging.nl/en/bwv/bwv-156.

- BWV 111: seis movimentos com traduções próprias preliminares PT/EN e comentários em docs/editorial/bwv111-1-2.json, bwv111-3-4.json, bwv111-5-6.json. Texto original dos movimentos 3–6 ainda precisa ser incorporado e comparado ao libreto histórico. Não contabilizar como ficha publicada. Fonte: https://sites.ualberta.ca/~wfb/cantatas/111.html.

## Lote de 07/12/2026 — Epifania, Purificação, Anunciação e Páscoa

- Base publicada `24b7a17`: 207 registros, 27 estudos preliminares e 174 movimentos. O lote inclui BWV 1, 4, 14, 73, 82, 83, 111, 125, 144 e 156 em quatro módulos. São 58 movimentos com contexto, formação, guias de escuta e traduções próprias PT/EN, chegando a 37 estudos preliminares e 232 movimentos. A compilação produz a fila restante em `acervo-status.json`.
- As fichas identificam as transcrições históricas e as edições usadas para cotejo. Destacam as diferenças do libreto quando verificadas, como BWV 14 e 82. Para parte das obras, o cotejo integral com uma edição crítica e a revisão especializada ainda estão pendentes. BWV 81 fica em pesquisa fora da compilação.
- Os anexos discográficos apontam para gravações de intérpretes reais ou catálogos explícitos. Nas BWV 83 e 125, os links verificados são por movimento. Metadados oficiais confirmam identidades de concertos e faixas quando disponíveis, sem equivaler à confirmação de reprodução externa. Nenhuma nova mídia foi copiada para o site.
- O [artefato anterior de fontes](https://github.com/henrimacario/in-bach-we-trust/actions/runs/47325150000/artifacts/15836379062) existe. O download local foi bloqueado pelo proxy. O workflow de pesquisa permite indicar a execução anterior e reaproveitar os candidatos por meio do download oficial do GitHub Actions. O script também aceita `--reuse DIRETÓRIO` para artefatos já extraídos. Relatórios, origem e SHA-256 registrado são confrontados antes do reuso. Os candidatos auxiliares encontrados em transcrições históricas e fac-símiles seguem em pesquisa, sem publicação automática.
- A numeração atual omite alguns identificadores e variantes alfanuméricas. A reconciliação com o catálogo de obras e a classificação das transmissões fragmentárias permanecem pendentes.
